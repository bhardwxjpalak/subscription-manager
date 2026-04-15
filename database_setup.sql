CREATE DATABASE IF NOT EXISTS subscription_manager
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'sim_user'@'localhost' IDENTIFIED BY 'sim_password';
GRANT ALL PRIVILEGES ON subscription_manager.* TO 'sim_user'@'localhost';
FLUSH PRIVILEGES;
