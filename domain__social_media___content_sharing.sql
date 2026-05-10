-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 17, 2025 at 06:02 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `domain: social media / content sharing`
--

-- --------------------------------------------------------

--
-- Table structure for table `comments`
--

CREATE TABLE `comments` (
  `Comment_ID` int(11) NOT NULL,
  `Post_ID` int(11) NOT NULL,
  `User_ID` int(11) NOT NULL,
  `Content` text NOT NULL,
  `Created_At` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `comments`
--

INSERT INTO `comments` (`Comment_ID`, `Post_ID`, `User_ID`, `Content`, `Created_At`) VALUES
(1, 1, 2, 'Good luck bro, you can do it.', '2025-12-17 16:29:39'),
(2, 1, 3, 'Best of luck!', '2025-12-17 16:29:39'),
(3, 4, 1, 'That Space Marine armor looks sick.', '2025-12-17 16:29:39'),
(4, 4, 2, 'I am planning to start painting mine soon.', '2025-12-17 16:29:39');

-- --------------------------------------------------------

--
-- Table structure for table `groups`
--

CREATE TABLE `groups` (
  `Group_ID` int(11) NOT NULL,
  `Group_Name` varchar(100) NOT NULL,
  `Description` text DEFAULT NULL,
  `Is_Private` tinyint(1) DEFAULT 0,
  `Created_By` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `groups`
--

INSERT INTO `groups` (`Group_ID`, `Group_Name`, `Description`, `Is_Private`, `Created_By`) VALUES
(101, 'Beykoz Uni Students', 'General chat for students', 0, 1),
(102, 'Security Project Team', 'Private group for project', 1, 2),
(103, 'Gamers Turkey', 'Game discussions', 0, 4);

-- --------------------------------------------------------

--
-- Table structure for table `group_members`
--

CREATE TABLE `group_members` (
  `Group_ID` int(11) NOT NULL,
  `User_ID` int(11) NOT NULL,
  `Role` varchar(20) DEFAULT 'Member',
  `Joined_At` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `group_members`
--

INSERT INTO `group_members` (`Group_ID`, `User_ID`, `Role`, `Joined_At`) VALUES
(101, 1, 'Admin', '2025-12-17 16:21:56'),
(101, 2, 'Member', '2025-12-17 16:21:56'),
(101, 3, 'Member', '2025-12-17 16:21:56'),
(102, 1, 'Member', '2025-12-17 16:21:56'),
(102, 2, 'Admin', '2025-12-17 16:21:56'),
(103, 1, 'Member', '2025-12-17 16:21:56'),
(103, 4, 'Admin', '2025-12-17 16:21:56');

-- --------------------------------------------------------

--
-- Table structure for table `likes`
--

CREATE TABLE `likes` (
  `Post_ID` int(11) NOT NULL,
  `User_ID` int(11) NOT NULL,
  `Liked_At` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `likes`
--

INSERT INTO `likes` (`Post_ID`, `User_ID`, `Liked_At`) VALUES
(1, 2, '2025-12-17 16:22:40'),
(1, 3, '2025-12-17 16:22:40'),
(1, 4, '2025-12-17 16:22:40'),
(3, 4, '2025-12-17 16:22:40'),
(4, 1, '2025-12-17 16:22:40'),
(4, 2, '2025-12-17 16:22:40');

-- --------------------------------------------------------

--
-- Table structure for table `messages`
--

CREATE TABLE `messages` (
  `Message_ID` int(11) NOT NULL,
  `Sender_ID` int(11) NOT NULL,
  `Receiver_ID` int(11) NOT NULL,
  `Message_Text` text NOT NULL,
  `Is_Read` tinyint(1) DEFAULT 0,
  `Sent_At` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `messages`
--

INSERT INTO `messages` (`Message_ID`, `Sender_ID`, `Receiver_ID`, `Message_Text`, `Is_Read`, `Sent_At`) VALUES
(1, 1, 2, 'Hey, how is the project going?', 1, '2025-12-17 16:28:58'),
(2, 2, 1, 'I set up the database schema, writing the report now.', 1, '2025-12-17 16:28:58'),
(3, 1, 2, 'Great, I finished the ER diagram.', 0, '2025-12-17 16:28:58');

-- --------------------------------------------------------

--
-- Table structure for table `posts`
--

CREATE TABLE `posts` (
  `Post_ID` int(11) NOT NULL,
  `User_ID` int(11) NOT NULL,
  `Group_ID` int(11) DEFAULT NULL,
  `Content` text NOT NULL,
  `Created_At` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `posts`
--

INSERT INTO `posts` (`Post_ID`, `User_ID`, `Group_ID`, `Content`, `Created_At`) VALUES
(1, 1, NULL, 'Working on the Database Systems project, need help with SQL!', '2025-12-17 16:22:15'),
(2, 2, 102, 'I have uploaded the project files to the Drive folder.', '2025-12-17 16:22:15'),
(3, 3, NULL, 'The weather is amazing today, going out for photography.', '2025-12-16 16:22:15'),
(4, 4, 103, 'The new Warhammer 40k figures look legendary!', '2025-12-15 16:22:15'),
(5, 1, 101, 'Has the exam schedule been announced yet?', '2025-12-14 16:22:15');

-- --------------------------------------------------------

--
-- Table structure for table `reports`
--

CREATE TABLE `reports` (
  `Report_ID` int(11) NOT NULL,
  `Reporter_ID` int(11) NOT NULL,
  `Post_ID` int(11) DEFAULT NULL,
  `Comment_ID` int(11) DEFAULT NULL,
  `Reason` text NOT NULL,
  `Reported_At` timestamp NOT NULL DEFAULT current_timestamp()
) ;

--
-- Dumping data for table `reports`
--

INSERT INTO `reports` (`Report_ID`, `Reporter_ID`, `Post_ID`, `Comment_ID`, `Reason`, `Reported_At`) VALUES
(1, 3, 4, NULL, 'This looks like spam content.', '2025-12-17 16:28:20');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `User_ID` int(11) NOT NULL,
  `Username` varchar(50) NOT NULL,
  `Email` varchar(100) NOT NULL,
  `Password_Hash` varchar(255) NOT NULL,
  `Bio` text DEFAULT NULL,
  `Created_At` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`User_ID`, `Username`, `Email`, `Password_Hash`, `Bio`, `Created_At`) VALUES
(1, 'ali_aksakal', 'ali@beykoz.edu.tr', 'hash123', 'Computer Engineering Student', '2025-12-17 16:21:13'),
(2, 'talip_alkoc', 'talip@beykoz.edu.tr', 'hash456', 'System Security Enthusiast', '2025-12-17 16:21:13'),
(3, 'ayse_yilmaz', 'ayse@mail.com', 'hash789', 'Photography lover', '2025-12-17 16:21:13'),
(4, 'mehmet_demir', 'mehmet@mail.com', 'hash321', 'Gamer & Streamer', '2025-12-17 16:21:13'),
(5, 'bot_user', 'bot@mail.com', 'hash000', 'Just a bot', '2025-12-17 16:21:13');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `comments`
--
ALTER TABLE `comments`
  ADD PRIMARY KEY (`Comment_ID`),
  ADD KEY `Post_ID` (`Post_ID`),
  ADD KEY `User_ID` (`User_ID`);

--
-- Indexes for table `groups`
--
ALTER TABLE `groups`
  ADD PRIMARY KEY (`Group_ID`),
  ADD KEY `Created_By` (`Created_By`);

--
-- Indexes for table `group_members`
--
ALTER TABLE `group_members`
  ADD PRIMARY KEY (`Group_ID`,`User_ID`),
  ADD KEY `User_ID` (`User_ID`);

--
-- Indexes for table `likes`
--
ALTER TABLE `likes`
  ADD PRIMARY KEY (`Post_ID`,`User_ID`),
  ADD KEY `User_ID` (`User_ID`);

--
-- Indexes for table `messages`
--
ALTER TABLE `messages`
  ADD PRIMARY KEY (`Message_ID`),
  ADD KEY `Sender_ID` (`Sender_ID`),
  ADD KEY `Receiver_ID` (`Receiver_ID`);

--
-- Indexes for table `posts`
--
ALTER TABLE `posts`
  ADD PRIMARY KEY (`Post_ID`),
  ADD KEY `Group_ID` (`Group_ID`),
  ADD KEY `idx_posts_user_date` (`User_ID`,`Created_At`);

--
-- Indexes for table `reports`
--
ALTER TABLE `reports`
  ADD PRIMARY KEY (`Report_ID`),
  ADD KEY `Reporter_ID` (`Reporter_ID`),
  ADD KEY `Post_ID` (`Post_ID`),
  ADD KEY `Comment_ID` (`Comment_ID`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`User_ID`),
  ADD UNIQUE KEY `Username` (`Username`);

--
-- Constraints for dumped tables
--

--
-- Constraints for table `comments`
--
ALTER TABLE `comments`
  ADD CONSTRAINT `comments_ibfk_1` FOREIGN KEY (`Post_ID`) REFERENCES `posts` (`Post_ID`),
  ADD CONSTRAINT `comments_ibfk_2` FOREIGN KEY (`User_ID`) REFERENCES `users` (`User_ID`);

--
-- Constraints for table `groups`
--
ALTER TABLE `groups`
  ADD CONSTRAINT `groups_ibfk_1` FOREIGN KEY (`Created_By`) REFERENCES `users` (`User_ID`);

--
-- Constraints for table `group_members`
--
ALTER TABLE `group_members`
  ADD CONSTRAINT `group_members_ibfk_1` FOREIGN KEY (`Group_ID`) REFERENCES `groups` (`Group_ID`),
  ADD CONSTRAINT `group_members_ibfk_2` FOREIGN KEY (`User_ID`) REFERENCES `users` (`User_ID`);

--
-- Constraints for table `likes`
--
ALTER TABLE `likes`
  ADD CONSTRAINT `likes_ibfk_1` FOREIGN KEY (`Post_ID`) REFERENCES `posts` (`Post_ID`),
  ADD CONSTRAINT `likes_ibfk_2` FOREIGN KEY (`User_ID`) REFERENCES `users` (`User_ID`);

--
-- Constraints for table `messages`
--
ALTER TABLE `messages`
  ADD CONSTRAINT `messages_ibfk_1` FOREIGN KEY (`Sender_ID`) REFERENCES `users` (`User_ID`),
  ADD CONSTRAINT `messages_ibfk_2` FOREIGN KEY (`Receiver_ID`) REFERENCES `users` (`User_ID`);

--
-- Constraints for table `posts`
--
ALTER TABLE `posts`
  ADD CONSTRAINT `posts_ibfk_1` FOREIGN KEY (`User_ID`) REFERENCES `users` (`User_ID`),
  ADD CONSTRAINT `posts_ibfk_2` FOREIGN KEY (`Group_ID`) REFERENCES `groups` (`Group_ID`);

--
-- Constraints for table `reports`
--
ALTER TABLE `reports`
  ADD CONSTRAINT `reports_ibfk_1` FOREIGN KEY (`Reporter_ID`) REFERENCES `users` (`User_ID`),
  ADD CONSTRAINT `reports_ibfk_2` FOREIGN KEY (`Post_ID`) REFERENCES `posts` (`Post_ID`),
  ADD CONSTRAINT `reports_ibfk_3` FOREIGN KEY (`Comment_ID`) REFERENCES `comments` (`Comment_ID`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
