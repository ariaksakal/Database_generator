import json
import re
import time
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from models import db, Project, BusinessRule, TableDef, ColumnDef
from openai import OpenAI

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

client = OpenAI(api_key="") 

db.init_app(app)

# --- YARDIMCI FONKSİYONLAR ---
def to_bool(val):
    if isinstance(val, bool): return val
    if isinstance(val, str):
        return val.lower() in ['true', '1', 'yes', 'pk', 'primary']
    return False

def clean_and_parse_json(content):
    try:
        content = content.strip()
        if "```" in content:
            content = re.sub(r"```json|```", "", content).strip()
        return json.loads(content)
    except:
        try:
            match = re.search(r'(\{.*\}|\[.*\])', content, re.DOTALL)
            if match: return json.loads(match.group(1))
        except:
            return None

def find_key(data_dict, potential_keys, default_val):
    if not isinstance(data_dict, dict): return default_val
    for key in potential_keys:
        if key in data_dict: return data_dict[key]
    return default_val

# --- MERMAID İSİM TEMİZLEYİCİ (SYNTAX ERROR FIX) ---
def sanitize_for_mermaid(text):
    if not text: return "Unknown"
    # Türkçe ve özel karakter temizliği
    replacements = {
        'ı': 'i', 'İ': 'I', 'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U',
        'ş': 's', 'Ş': 'S', 'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C',
        ' ': '_', '-': '_', '.': '', '/': '_', '(': '', ')': '', "'": "", '"': ""
    }
    for search, replace in replacements.items():
        text = text.replace(search, replace)
    return re.sub(r'[^a-zA-Z0-9_]', '', text)


def generate_mermaid_code(tables):
    if not tables: return "graph TD; A[No Tables] --> B[Click 0NF];"
    
    current_stage = tables[0].normalization_stage if tables else "0NF"
    code_lines = ["erDiagram"]
    
    # 1. Tabloları Çiz
    for table in tables:
        t_clean = sanitize_for_mermaid(table.name)
        code_lines.append(f"  {t_clean} {{")
        for col in table.columns:
            d_type = col.data_type if col.data_type else "VARCHAR"
            c_type = sanitize_for_mermaid(d_type)
            c_name = sanitize_for_mermaid(col.name)
            
            pk_txt = "PK" if col.is_primary_key else ""
            fk_txt = "FK" if col.is_foreign_key else ""
            label = f"{pk_txt} {fk_txt}".strip()
            
            code_lines.append(f"    {c_type} {c_name} {label}")
        code_lines.append("  }")
    
    if "0NF" not in current_stage and "1NF" not in current_stage:
        for table in tables:
            t_clean = sanitize_for_mermaid(table.name)
            for col in table.columns:
                if col.is_foreign_key:
                    target_base = col.name.lower().replace("_id", "").replace("id", "")
                    for target in tables:
                        pt_clean = sanitize_for_mermaid(target.name)
                        # Gevşek eşleştirme (User -> user_id)
                        if pt_clean.lower() in [target_base, target_base + "s", target_base + "es"]:
                            code_lines.append(f"  {pt_clean} ||--o{{ {t_clean} : has")

    return "\n".join(code_lines)

# --- ROUTE'LAR ---

@app.route('/')
def index():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template('index.html', projects=projects)

@app.route('/create_project', methods=['POST'])
def create_project():
    name = request.form['name']
    description = request.form['description']
    new_project = Project(name=name, description=description)
    db.session.add(new_project)
    db.session.commit()
    try: extract_business_rules(new_project.id, description)
    except: pass
    return redirect(url_for('project_detail', project_id=new_project.id))

@app.route('/project/<int:project_id>')
def project_detail(project_id):
    project = Project.query.get_or_404(project_id)
    rules = BusinessRule.query.filter_by(project_id=project_id).all()
    mermaid_code = generate_mermaid_code(project.tables)
    return render_template('project_detail.html', project=project, rules=rules, mermaid_code=mermaid_code)

@app.route('/generate_tables/<int:project_id>', methods=['POST'])
def generate_tables(project_id):
    rules = BusinessRule.query.filter_by(project_id=project_id).all()
    rules_text = "\n".join([f"{r.statement}" for r in rules])
    
    prompt = f"""
    Create a 0NF (Unnormalized Draft) Schema.
    Context Rules: {rules_text}
    
    INSTRUCTIONS:
    1. Create EXACTLY 1 Big Table named "BigDataSheet".
    2. INVENT AT LEAST 10-15 COLUMNS. Even if rules are short, add standard fields:
       - Customer: Name, Surname, Email, Phone, Address, City, ZipCode
       - Order: OrderID, Date, TotalAmount
       - Product: ProductID, ProductName, Category, SupplierName, SupplierPhone
    3. Include repeating groups (e.g. "Items" column).
    4. NO Primary Keys, NO Foreign Keys.
    5. Return JSON: {{ "tables": [ {{ "name": "BigDataSheet", "columns": [ {{ "name": "...", "type": "..." }} ] }} ] }}
    """
    call_ai_and_save_tables(project_id, prompt, '0NF (Draft)')
    return redirect(url_for('project_detail', project_id=project_id))


@app.route('/normalize/<int:project_id>/<string:stage>', methods=['POST'])
def normalize_tables(project_id, stage):
    project = Project.query.get_or_404(project_id)
    rules = BusinessRule.query.filter_by(project_id=project_id).all()
    rules_text = "\n".join([r.statement for r in rules])
    
    # 0NF'deki zengin sütunları kaynak olarak al
    source_cols = []
    if project.tables:
        for t in project.tables:
            if "BigData" in t.name or len(t.columns) > 5:
                for c in t.columns: source_cols.append(c.name)
                break
    
    cols_text = ", ".join(source_cols) if source_cols else "Invent standard e-commerce columns."

    if stage == "1NF":
        prompt = f"""
        Convert these columns into 1NF (First Normal Form).
        Source Columns: {cols_text}
        
        RULES:
        1. Eliminate repeating groups.
        2. Keep it flat (max 2-3 tables).
        3. DO NOT create relationships (Foreign Keys) yet.
        4. Return JSON.
        """
    elif stage == "2NF":
        # 2NF
        prompt = f"""
        Convert these columns into 2NF (Second Normal Form).
        Source Columns: {cols_text}
        Rules: {rules_text}
        
        RULES:
        1. Create multiple tables (User, Product, Order).
        2. Define Primary Keys.
        3. CRITICAL: YOU MUST KEEP Transitive Dependencies! 
           - Example: Keep 'City' and 'ZipCode' in the Customer table.
           - DO NOT separate 'Location' or 'Supplier' into new tables yet.
        4. Return JSON.
        """
    else: # 3NF
        
        prompt = f"""
        Convert these columns into 3NF (Third Normal Form).
        Source Columns: {cols_text}
        Rules: {rules_text}
        
        RULES:
        1. NOW remove Transitive Dependencies (Separate City/Zip, Supplier Info).
        2. Expecting 4+ Tables.
        3. Finalize all Foreign Keys.
        4. Return JSON.
        """

    call_ai_and_save_tables(project_id, prompt, stage)
    return redirect(url_for('project_detail', project_id=project_id))

def call_ai_and_save_tables(project_id, prompt, stage_label):
    max_retries = 2
    for attempt in range(max_retries):
        try:
            prompt += "\nReturn JSON only. Keys: 'name', 'columns' [{'name', 'type', 'pk', 'fk'}]."
            response = client.chat.completions.create(
                model="gpt-4o",
                response_format={ "type": "json_object" },
                messages=[{"role": "user", "content": prompt}]
            )
            data = clean_and_parse_json(response.choices[0].message.content)
            
            target_list = []
            if data:
                if 'tables' in data: target_list = data['tables']
                elif isinstance(data, list): target_list = data
                elif 'name' in data: target_list = [data]
            
            if not target_list: continue

            # --- SİLME İŞLEMİ (ÇÖP TEMİZLİĞİ) ---
            db.session.rollback()
            current_project = Project.query.get(project_id)
            for table in current_project.tables:
                db.session.delete(table)
            db.session.commit()
            
            # --- YENİ KAYIT ---
            for t in target_list:
                t_name = find_key(t, ['name', 'tableName'], f"Table_{int(time.time())}")
                new_table = TableDef(project_id=project_id, name=str(t_name), normalization_stage=stage_label)
                db.session.add(new_table)
                db.session.flush()
                
                cols = t.get('columns', [])
                used_names = set()
                
                for idx, c in enumerate(cols):
                    raw_name = find_key(c, ['name', 'col'], 'col')
                    c_name = str(raw_name).strip()
                    
                    # DUPLICATE İSİM FİX
                    if c_name.lower() == 'col' or c_name in used_names or not c_name:
                        c_name = f"{c_name}_{idx+1}"
                        if c_name in used_names: c_name = f"col_{int(time.time())}_{idx}"
                    used_names.add(c_name)

                    c_type = find_key(c, ['type', 'dtype'], 'VARCHAR')
                    is_pk = to_bool(find_key(c, ['pk', 'is_pk'], False))
                    is_fk = to_bool(find_key(c, ['fk', 'is_fk'], False))
                    
                    db.session.add(ColumnDef(
                        table_id=new_table.id,
                        name=c_name,
                        data_type=str(c_type),
                        is_primary_key=is_pk,
                        is_foreign_key=is_fk,
                        constraints=""
                    ))
            db.session.commit()
            break
        except Exception as e:
            db.session.rollback()
            time.sleep(1)

# =========================================================
# MISSING RULES & EXTRACT 
# =========================================================
@app.route('/detect_missing_rules/<int:project_id>', methods=['POST'])
def detect_missing_rules(project_id):
    try:
        rules = BusinessRule.query.filter_by(project_id=project_id).all()
        rules_text = "\n".join([r.statement for r in rules]) if rules else "No rules."
        
        prompt = f"""
        Analyze: "{rules_text}". Identify 3 MISSING rules.
        RETURN JSON: {{ "rules": [ {{ "statement": "...", "rationale": "..." }} ] }}
        IMPORTANT: 'rationale' field is MANDATORY.
        """
        
        resp = client.chat.completions.create(model="gpt-4o", response_format={"type": "json_object"}, messages=[{"role": "user", "content": prompt}])
        data = clean_and_parse_json(resp.choices[0].message.content)
        
        if data and 'rules' in data:
            for i, item in enumerate(data['rules']):
                exists = BusinessRule.query.filter_by(project_id=project_id, statement=item['statement']).first()
                if not exists:
                    # Fallback Rationale
                    rat_text = item.get('rationale') or "Critical Missing Requirement (AI Detected)"
                    code = f"MR-{int(time.time())%1000}-{i}"
                    db.session.add(BusinessRule(project_id=project_id, rule_code=code, rule_type='Missing', statement=item.get('statement'), rationale=rat_text))
            db.session.commit()
    except: pass
    return redirect(url_for('project_detail', project_id=project_id))

def extract_business_rules(pid, text):
    try:
        prompt = f"""
        Extract rules from: '{text}'. 
        Return JSON {{'rules': [{{'statement': '...', 'type': 'Operational', 'rationale': '...'}}]}}
        Rationale is MANDATORY.
        """
        resp = client.chat.completions.create(model="gpt-4o", response_format={"type":"json_object"}, messages=[{"role":"user", "content":prompt}])
        data = clean_and_parse_json(resp.choices[0].message.content)
        for i, r in enumerate(data.get('rules', [])):
            rat_text = r.get('rationale') or "Standard Requirement"
            db.session.add(BusinessRule(project_id=pid, rule_code=f"BR-{i+1:02d}", rule_type=r.get('type','General'), statement=r.get('statement'), rationale=rat_text))
        db.session.commit()
    except: pass

# =========================================================
# SQL GENERATOR (XAMPP UYUMLU + BUSINESS RULES TABLOSU)
# =========================================================
@app.route('/generate_sql/<int:project_id>')
def generate_sql_code(project_id):
    project = Project.query.get_or_404(project_id)
    rules = BusinessRule.query.filter_by(project_id=project_id).all()
    
    sql_parts = [f"-- MySQL Compatible SQL Script\n-- Project: {project.name}\n-- Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"]
    
    # [1] BUSINESS RULES TABLE (Hoca İstedi)
    sql_parts.append("-- [1] BUSINESS RULES TABLE")
    sql_parts.append("CREATE TABLE `BusinessRules` (\n  `RuleCode` VARCHAR(50) NOT NULL,\n  `RuleType` VARCHAR(50),\n  `Description` TEXT,\n  `Rationale` TEXT,\n  PRIMARY KEY (`RuleCode`)\n) ENGINE=InnoDB;\n")
    if rules:
        sql_parts.append("-- Inserting Rules")
        for r in rules:
            desc = r.statement.replace("'", "''") 
            rat = r.rationale.replace("'", "''") if r.rationale else "Standard"
            sql_parts.append(f"INSERT INTO `BusinessRules` VALUES ('{r.rule_code}', '{r.rule_type}', '{desc}', '{rat}');")
        sql_parts.append("\n")

    # [2] PROJECT TABLES
    sql_parts.append("-- [2] PROJECT TABLES")
    schema_summary = []
    for t in project.tables:
        col_defs = []
        schema_summary.append(f"Table: {t.name}")
        for c in t.columns:
            # Tip Düzeltme (MySQL/XAMPP)
            d_type = c.data_type.upper().strip() if c.data_type else "VARCHAR(255)"
            if "VARCHAR" in d_type and "(" not in d_type: d_type = "VARCHAR(255)"
            elif "STRING" in d_type: d_type = "VARCHAR(255)"
            elif "INT" in d_type: d_type = "INT"
            
            line = f"`{c.name}` {d_type}"
            if c.is_primary_key and "INT" in d_type: line += " AUTO_INCREMENT"
            col_defs.append(line)
        pks = [f"`{c.name}`" for c in t.columns if c.is_primary_key]
        if pks: col_defs.append(f"PRIMARY KEY ({', '.join(pks)})")
        sql_parts.append(f"CREATE TABLE `{t.name}` (\n  " + ",\n  ".join(col_defs) + "\n) ENGINE=InnoDB;")

    # [3] AUDIT LOGS
    sql_parts.append("\n-- [3] AUDIT LOGGING")
    sql_parts.append("""
CREATE TABLE `AuditLogs` (
  `LogID` INT AUTO_INCREMENT,
  `Action` VARCHAR(50),
  `TableName` VARCHAR(100),
  `Description` VARCHAR(255),
  `Timestamp` DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`LogID`)
) ENGINE=InnoDB;
""")

    # [4] TRIGGERLAR (Missing Rules Fix + Security)
    rules_text = "\n".join([f"{r.rule_code}: {r.statement}" for r in rules])
    schema_text = "\n".join(schema_summary)
    
    trigger_prompt = f"""
    Generate MySQL TRIGGERS. Schema: {schema_text} Rules: {rules_text}
    1. Create 2 Fixing Rule triggers (BEFORE INSERT/UPDATE) to enforce rules. Use SIGNAL SQLSTATE '45000'.
    2. Create 1 Audit Log trigger (AFTER DELETE).
    3. Use DELIMITER // syntax.
    Return SQL only.
    """
    try:
        resp = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": trigger_prompt}])
        sql_parts.append("\n-- [4] TRIGGERS\n" + resp.choices[0].message.content.replace("```sql", "").replace("```", ""))
    except: pass

    final_sql = "\n\n".join(sql_parts)
    return render_template('sql_output.html', project=project, sql_code=final_sql)

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(debug=True)