from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Project(db.Model):
    __tablename__ = 'projects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    domain = db.Column(db.String(100))
    description = db.Column(db.Text) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    business_rules = db.relationship('BusinessRule', backref='project', lazy=True, cascade="all, delete")
    tables = db.relationship('TableDef', backref='project', lazy=True, cascade="all, delete")


class BusinessRule(db.Model):
    __tablename__ = 'business_rules'
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    rule_code = db.Column(db.String(10), nullable=False) 
    rule_type = db.Column(db.String(50)) 
    statement = db.Column(db.Text, nullable=False) 
    er_component = db.Column(db.String(50)) 
    rationale = db.Column(db.Text) 


class TableDef(db.Model):
    __tablename__ = 'table_defs'
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    name = db.Column(db.String(50), nullable=False) 
    normalization_stage = db.Column(db.String(10), default='0NF') # 0NF, 1NF, 2NF, 3NF
    
    columns = db.relationship('ColumnDef', backref='table', lazy=True, cascade="all, delete")


class ColumnDef(db.Model):
    __tablename__ = 'column_defs'
    id = db.Column(db.Integer, primary_key=True)
    table_id = db.Column(db.Integer, db.ForeignKey('table_defs.id'), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    data_type = db.Column(db.String(50)) # VARCHAR, INT vs.
    is_primary_key = db.Column(db.Boolean, default=False)
    is_foreign_key = db.Column(db.Boolean, default=False)
    constraints = db.Column(db.String(100)) # NOT NULL, UNIQUE vs.