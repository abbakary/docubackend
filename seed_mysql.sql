-- MySQL seed script for XAMPP / phpMyAdmin
-- Database: asset_management
-- Default app credentials: root with empty password
-- Demo login: admin@institution.gov / password123

CREATE DATABASE IF NOT EXISTS asset_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE asset_management;

SET NAMES utf8mb4;

DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS compliance_checks;
DROP TABLE IF EXISTS compliance_alerts;
DROP TABLE IF EXISTS compliance_rules;
DROP TABLE IF EXISTS dependencies;
DROP TABLE IF EXISTS asset_relationships;
DROP TABLE IF EXISTS documents;
DROP TABLE IF EXISTS ai_suggestions;
DROP TABLE IF EXISTS ai_models;
DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS assets;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
  id VARCHAR(36) PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  name VARCHAR(255) NOT NULL,
  hashed_password VARCHAR(255) NOT NULL,
  role VARCHAR(50) NOT NULL,
  department VARCHAR(255) DEFAULT NULL,
  avatar VARCHAR(500) DEFAULT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  last_login DATETIME DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE departments (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  code VARCHAR(50) NOT NULL,
  asset_count INT NOT NULL DEFAULT 0,
  user_count INT NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE assets (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  serial_number VARCHAR(100) NOT NULL UNIQUE,
  category VARCHAR(100) NOT NULL,
  department VARCHAR(255) NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'active',
  value DOUBLE NOT NULL DEFAULT 0,
  purchase_date DATETIME DEFAULT NULL,
  location VARCHAR(255) DEFAULT NULL,
  lat DOUBLE DEFAULT NULL,
  lng DOUBLE DEFAULT NULL,
  description TEXT DEFAULT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE documents (
  id VARCHAR(36) PRIMARY KEY,
  asset_id VARCHAR(36) DEFAULT NULL,
  name VARCHAR(255) NOT NULL,
  type VARCHAR(50) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  file_size INT NOT NULL DEFAULT 0,
  mime_type VARCHAR(100) DEFAULT NULL,
  uploaded_by VARCHAR(36) NOT NULL,
  uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expiry_date DATETIME DEFAULT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'active',
  ai_classified BOOLEAN NOT NULL DEFAULT FALSE,
  ai_confidence DOUBLE DEFAULT NULL,
  ocr_text TEXT DEFAULT NULL,
  tags VARCHAR(500) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ai_suggestions (
  id VARCHAR(36) PRIMARY KEY,
  type VARCHAR(50) NOT NULL,
  asset_id VARCHAR(36) DEFAULT NULL,
  asset_name VARCHAR(255) DEFAULT NULL,
  related_asset_id VARCHAR(36) DEFAULT NULL,
  related_asset_name VARCHAR(255) DEFAULT NULL,
  document_id VARCHAR(36) DEFAULT NULL,
  suggestion TEXT NOT NULL,
  reason TEXT NOT NULL,
  confidence DOUBLE NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'pending',
  priority VARCHAR(50) NOT NULL DEFAULT 'medium',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  reviewed_by VARCHAR(36) DEFAULT NULL,
  reviewed_at DATETIME DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ai_models (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  type VARCHAR(50) NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'active',
  accuracy DOUBLE NOT NULL DEFAULT 0,
  version VARCHAR(50) NOT NULL DEFAULT '1.0.0',
  last_trained DATETIME DEFAULT NULL,
  training_data_count INT NOT NULL DEFAULT 0,
  description TEXT DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE audit_logs (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  user_name VARCHAR(255) NOT NULL,
  user_role VARCHAR(50) NOT NULL,
  action VARCHAR(50) NOT NULL,
  entity_type VARCHAR(50) NOT NULL,
  entity_id VARCHAR(36) NOT NULL,
  entity_name VARCHAR(255) NOT NULL,
  details TEXT DEFAULT NULL,
  ip_address VARCHAR(50) DEFAULT NULL,
  timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status VARCHAR(50) NOT NULL DEFAULT 'success'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE compliance_rules (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  required_documents VARCHAR(500) NOT NULL,
  asset_categories VARCHAR(500) NOT NULL,
  frequency VARCHAR(50) NOT NULL DEFAULT 'annually',
  severity VARCHAR(50) NOT NULL DEFAULT 'medium',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE compliance_alerts (
  id VARCHAR(36) PRIMARY KEY,
  alert_type VARCHAR(50) NOT NULL,
  message TEXT NOT NULL,
  asset_id VARCHAR(36) NOT NULL,
  severity VARCHAR(50) NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'open'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE compliance_checks (
  id VARCHAR(36) PRIMARY KEY,
  rule_id VARCHAR(36) NOT NULL,
  rule_name VARCHAR(255) NOT NULL,
  asset_id VARCHAR(36) DEFAULT NULL,
  asset_name VARCHAR(255) DEFAULT NULL,
  status VARCHAR(50) NOT NULL,
  score DOUBLE NOT NULL,
  findings TEXT NOT NULL,
  checked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  next_check_at DATETIME DEFAULT NULL,
  checked_by VARCHAR(36) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notifications (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  type VARCHAR(50) NOT NULL,
  title VARCHAR(255) NOT NULL,
  message TEXT NOT NULL,
  is_read BOOLEAN NOT NULL DEFAULT FALSE,
  priority VARCHAR(50) NOT NULL DEFAULT 'medium',
  link VARCHAR(500) DEFAULT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE asset_relationships (
  id VARCHAR(36) PRIMARY KEY,
  parent_asset_id VARCHAR(36) NOT NULL,
  child_asset_id VARCHAR(36) NOT NULL,
  parent_asset_name VARCHAR(255) NOT NULL,
  child_asset_name VARCHAR(255) NOT NULL,
  relationship_type VARCHAR(50) NOT NULL,
  confidence DOUBLE NOT NULL DEFAULT 100,
  created_by VARCHAR(36) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ai_suggested BOOLEAN NOT NULL DEFAULT FALSE,
  status VARCHAR(50) NOT NULL DEFAULT 'active'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE dependencies (
  id VARCHAR(36) PRIMARY KEY,
  source_asset_id VARCHAR(36) NOT NULL,
  target_asset_id VARCHAR(36) NOT NULL,
  source_asset_name VARCHAR(255) NOT NULL,
  target_asset_name VARCHAR(255) NOT NULL,
  dependency_type VARCHAR(50) NOT NULL,
  direction VARCHAR(50) NOT NULL DEFAULT 'unidirectional',
  criticality VARCHAR(50) NOT NULL DEFAULT 'medium',
  description TEXT DEFAULT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE tasks (
  id VARCHAR(36) PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'pending',
  priority VARCHAR(50) NOT NULL DEFAULT 'medium',
  assignee_id VARCHAR(36) NOT NULL,
  assignee_name VARCHAR(255) NOT NULL,
  due_date DATETIME DEFAULT NULL,
  progress INT NOT NULL DEFAULT 0,
  category VARCHAR(100) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at DATETIME DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed users
INSERT INTO users (id, email, name, hashed_password, role, department, avatar, is_active, created_at, last_login) VALUES
('11111111-1111-1111-1111-111111111111', 'admin@institution.gov', 'John Administrator', '$2b$12$UiUs57a3.JrLwJiSZgrunOAvJ4AG0WLvx8.j4EAk.6GhERAoiOo2i', 'admin', 'IT Department', '/avatars/admin.png', TRUE, NOW(), NOW()),
('22222222-2222-2222-2222-222222222222', 'officer@institution.gov', 'Sarah Intelligence', '$2b$12$UiUs57a3.JrLwJiSZgrunOAvJ4AG0WLvx8.j4EAk.6GhERAoiOo2i', 'asset_manager', 'Asset Management', '/avatars/officer.png', TRUE, NOW(), NOW()),
('33333333-3333-3333-3333-333333333333', 'auditor@institution.gov', 'Mike Auditor', '$2b$12$UiUs57a3.JrLwJiSZgrunOAvJ4AG0WLvx8.j4EAk.6GhERAoiOo2i', 'viewer', 'Internal Audit', '/avatars/auditor.png', TRUE, NOW(), NULL);

-- Seed departments
INSERT INTO departments (id, name, code, asset_count, user_count) VALUES
('a1111111-1111-1111-1111-111111111111', 'IT Department', 'IT', 18, 2),
('a2222222-2222-2222-2222-222222222222', 'Administration', 'ADM', 10, 1),
('a3333333-3333-3333-3333-333333333333', 'Operations', 'OPS', 14, 0),
('a4444444-4444-4444-4444-444444444444', 'Finance', 'FIN', 2, 0);

-- Seed assets
INSERT INTO assets (id, name, serial_number, category, department, status, value, purchase_date, location, lat, lng, description, created_at, updated_at) VALUES
('b1111111-1111-1111-1111-111111111111', 'Dell PowerEdge Server A', 'SRV-2024-001', 'IT Equipment', 'IT Department', 'active', 15000, DATE_SUB(NOW(), INTERVAL 400 DAY), 'Nairobi Data Center', -1.2921, 36.8219, 'Primary application server', NOW(), NOW()),
('b2222222-2222-2222-2222-222222222222', 'Dell PowerEdge Server B', 'SRV-2024-002', 'IT Equipment', 'IT Department', 'active', 15000, DATE_SUB(NOW(), INTERVAL 400 DAY), 'Nairobi Data Center', -1.2922, 36.8220, 'Replication server', NOW(), NOW()),
('b3333333-3333-3333-3333-333333333333', 'Cisco Core Switch 9500', 'NET-2024-001', 'Networking', 'IT Department', 'active', 12000, DATE_SUB(NOW(), INTERVAL 450 DAY), 'Network Rack 01', -1.2921, 36.8219, 'Core network switch', NOW(), NOW()),
('b4444444-4444-4444-4444-444444444444', 'APC Smart-UPS 10kVA A', 'UPS-2024-001', 'Power Equipment', 'IT Department', 'active', 6500, DATE_SUB(NOW(), INTERVAL 380 DAY), 'Power Room A', -1.2921, 36.8219, 'Backup power unit', NOW(), NOW()),
('b5555555-5555-5555-5555-555555555555', 'Toyota Land Cruiser Operations', 'VEH-2024-001', 'Vehicle', 'Operations', 'active', 85000, DATE_SUB(NOW(), INTERVAL 500 DAY), 'Fleet Yard', -1.2930, 36.8230, 'Operations vehicle', NOW(), NOW()),
('b6666666-6666-6666-6666-666666666666', 'HP LaserJet Enterprise Flow', 'PRT-2024-001', 'Office Equipment', 'Administration', 'active', 3200, DATE_SUB(NOW(), INTERVAL 300 DAY), 'Admin Office', -1.2925, 36.8222, 'Printer unit', NOW(), NOW()),
('b7777777-7777-7777-7777-777777777777', 'Facility FM200 Gas Suppression System', 'FAC-2024-001', 'Security', 'Operations', 'active', 19500, DATE_SUB(NOW(), INTERVAL 420 DAY), 'Server Room', -1.2921, 36.8219, 'Fire suppression system', NOW(), NOW()),
('b8888888-8888-8888-8888-888888888888', 'VMware vSphere Enterprise Plus Cluster License', 'LIC-2024-002', 'Software License', 'IT Department', 'active', 35000, DATE_SUB(NOW(), INTERVAL 350 DAY), 'Software Vault', -1.2921, 36.8219, 'Virtualization license', NOW(), NOW());

-- Seed documents
INSERT INTO documents (id, asset_id, name, type, file_path, file_size, mime_type, uploaded_by, uploaded_at, expiry_date, status, ai_classified, ai_confidence, ocr_text, tags) VALUES
('c1111111-1111-1111-1111-111111111111', 'b1111111-1111-1111-1111-111111111111', 'Dell Server Warranty A', 'warranty', '/documents/warranty-SRV-2024-001.html', 18432, 'text/html', '11111111-1111-1111-1111-111111111111', NOW(), DATE_ADD(NOW(), INTERVAL 365 DAY), 'active', TRUE, 95.0, 'Warranty document', 'warranty,server'),
('c2222222-2222-2222-2222-222222222222', 'b3333333-3333-3333-3333-333333333333', 'Cisco SmartNet Warranty', 'warranty', '/documents/warranty-NET-2024-001.html', 17408, 'text/html', '11111111-1111-1111-1111-111111111111', NOW(), DATE_ADD(NOW(), INTERVAL 730 DAY), 'active', TRUE, 96.0, 'Warranty document', 'warranty,network'),
('c3333333-3333-3333-3333-333333333333', 'b5555555-5555-5555-5555-555555555555', 'Land Cruiser Premium Insurance', 'insurance', '/documents/insurance-VEH-2024-001.html', 20192, 'text/html', '11111111-1111-1111-1111-111111111111', NOW(), DATE_SUB(NOW(), INTERVAL 30 DAY), 'expired', TRUE, 94.0, 'Insurance document', 'insurance,vehicle');

-- Seed AI models
INSERT INTO ai_models (id, name, type, status, accuracy, version, last_trained, training_data_count, description) VALUES
('d1111111-1111-1111-1111-111111111111', 'Document Classifier', 'classification', 'active', 97.8, '2.5.0', NOW(), 2845, 'OCR and semantic classification'),
('d2222222-2222-2222-2222-222222222222', 'Relationship Detector', 'relationship', 'active', 94.2, '1.8.0', NOW(), 1920, 'Infers dependencies from metadata'),
('d3333333-3333-3333-3333-333333333333', 'Compliance Analyzer', 'anomaly', 'active', 96.5, '1.6.0', NOW(), 1240, 'Audits compliance issues');

-- Seed AI suggestions
INSERT INTO ai_suggestions (id, type, asset_id, asset_name, related_asset_id, related_asset_name, document_id, suggestion, reason, confidence, status, priority, created_at, reviewed_by, reviewed_at) VALUES
('e1111111-1111-1111-1111-111111111111', 'dependency', 'b1111111-1111-1111-1111-111111111111', 'Dell PowerEdge Server A', 'b3333333-3333-3333-3333-333333333333', 'Cisco Core Switch 9500', 'c1111111-1111-1111-1111-111111111111', 'Add a dependency link between the server and switch.', 'The server depends on the core switch for network traffic.', 92.5, 'approved', 'high', NOW(), '11111111-1111-1111-1111-111111111111', NOW());

-- Seed audit logs
INSERT INTO audit_logs (id, user_id, user_name, user_role, action, entity_type, entity_id, entity_name, details, ip_address, timestamp, status) VALUES
('f1111111-1111-1111-1111-111111111111', '11111111-1111-1111-1111-111111111111', 'John Administrator', 'admin', 'login', 'user', '11111111-1111-1111-1111-111111111111', 'John Administrator', 'Successful login', '127.0.0.1', NOW(), 'success'),
('f2222222-2222-2222-2222-222222222222', '22222222-2222-2222-2222-222222222222', 'Sarah Intelligence', 'asset_manager', 'create', 'asset', 'b1111111-1111-1111-1111-111111111111', 'Dell PowerEdge Server A', 'Created asset record', '127.0.0.1', NOW(), 'success');

-- Seed compliance rules
INSERT INTO compliance_rules (id, name, description, required_documents, asset_categories, frequency, severity, is_active, created_at) VALUES
('g1111111-1111-1111-1111-111111111111', 'IT Equipment Documentation', 'Core IT assets must have warranty and invoice records.', 'warranty,invoice', 'IT Equipment', 'annually', 'high', TRUE, NOW()),
('g2222222-2222-2222-2222-222222222222', 'Vehicle Road Safety Compliance', 'Fleet vehicles must have valid insurance documents.', 'insurance', 'Vehicle', 'quarterly', 'critical', TRUE, NOW());

-- Seed compliance alerts and checks
INSERT INTO compliance_alerts (id, alert_type, message, asset_id, severity, status) VALUES
('h1111111-1111-1111-1111-111111111111', 'expired_document', 'Insurance document expiry is overdue.', 'b5555555-5555-5555-5555-555555555555', 'critical', 'open');

INSERT INTO compliance_checks (id, rule_id, rule_name, asset_id, asset_name, status, score, findings, checked_at, next_check_at, checked_by) VALUES
('i1111111-1111-1111-1111-111111111111', 'g2222222-2222-2222-2222-222222222222', 'Vehicle Road Safety Compliance', 'b5555555-5555-5555-5555-555555555555', 'Toyota Land Cruiser Operations', 'failed', 42.0, 'Insurance expired', NOW(), DATE_ADD(NOW(), INTERVAL 30 DAY), '11111111-1111-1111-1111-111111111111');

-- Seed notifications
INSERT INTO notifications (id, user_id, type, title, message, is_read, priority, link, created_at) VALUES
('j1111111-1111-1111-1111-111111111111', '11111111-1111-1111-1111-111111111111', 'ai_suggestion', 'New compliance warning', 'Expired insurance has been detected on a vehicle asset.', FALSE, 'high', '/compliance', NOW()),
('j2222222-2222-2222-2222-222222222222', '22222222-2222-2222-2222-222222222222', 'task', 'New task assigned', 'Please review the compliance alerts before the end of the week.', FALSE, 'medium', '/tasks', NOW());

-- Seed relationships and dependencies
INSERT INTO asset_relationships (id, parent_asset_id, child_asset_id, parent_asset_name, child_asset_name, relationship_type, confidence, created_by, created_at, ai_suggested, status) VALUES
('k1111111-1111-1111-1111-111111111111', 'b3333333-3333-3333-3333-333333333333', 'b1111111-1111-1111-1111-111111111111', 'Cisco Core Switch 9500', 'Dell PowerEdge Server A', 'dependency', 94.0, '11111111-1111-1111-1111-111111111111', NOW(), TRUE, 'active');

INSERT INTO dependencies (id, source_asset_id, target_asset_id, source_asset_name, target_asset_name, dependency_type, direction, criticality, description, status, created_at) VALUES
('l1111111-1111-1111-1111-111111111111', 'b3333333-3333-3333-3333-333333333333', 'b1111111-1111-1111-1111-111111111111', 'Cisco Core Switch 9500', 'Dell PowerEdge Server A', 'network', 'unidirectional', 'critical', 'Core switch provides network routes to server A.', 'active', NOW());

-- Seed tasks
INSERT INTO tasks (id, title, description, status, priority, assignee_id, assignee_name, due_date, progress, category, created_at, updated_at, completed_at) VALUES
('m1111111-1111-1111-1111-111111111111', 'Resolve compliance alerts', 'Review expired vehicle insurance and update the asset records.', 'in_progress', 'high', '22222222-2222-2222-2222-222222222222', 'Sarah Intelligence', DATE_ADD(NOW(), INTERVAL 5 DAY), 20, 'Compliance Auditing', NOW(), NOW(), NULL);

SELECT 'Database seeded successfully.' AS status;
