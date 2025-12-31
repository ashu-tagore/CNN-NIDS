import sqlite3
import json
from datetime import datetime
from config import Config

class Database:
    def __init__(self):
        self.db_path = Config.DATABASE_PATH
        self.init_db()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL NOT NULL,
                is_malicious BOOLEAN NOT NULL,
                features TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_detection(self, filename, file_type, prediction, confidence, is_malicious, features=None):
        """Insert a new detection record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        features_json = json.dumps(features) if features else None
        
        cursor.execute('''
            INSERT INTO detections (filename, file_type, prediction, confidence, is_malicious, features)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (filename, file_type, prediction, confidence, is_malicious, features_json))
        
        detection_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return detection_id
    
    def get_all_detections(self, limit=100):
        """Get all detection records"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM detections 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_detection_by_id(self, detection_id):
        """Get a specific detection by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM detections WHERE id = ?', (detection_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_statistics(self):
        """Get overall statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total detections
        cursor.execute('SELECT COUNT(*) as total FROM detections')
        total = cursor.fetchone()['total']
        
        # Malicious vs Benign
        cursor.execute('SELECT COUNT(*) as count FROM detections WHERE is_malicious = 1')
        malicious = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM detections WHERE is_malicious = 0')
        benign = cursor.fetchone()['count']
        
        # Attack type distribution
        cursor.execute('''
            SELECT prediction, COUNT(*) as count 
            FROM detections 
            GROUP BY prediction
        ''')
        attack_types = {row['prediction']: row['count'] for row in cursor.fetchall()}
        
        # Recent detections (last 24 hours)
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM detections 
            WHERE timestamp >= datetime('now', '-1 day')
        ''')
        recent = cursor.fetchone()['count']
        
        conn.close()
        
        return {
            'total': total,
            'malicious': malicious,
            'benign': benign,
            'attack_types': attack_types,
            'recent_24h': recent
        }
    
    def delete_detection(self, detection_id):
        """Delete a detection record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM detections WHERE id = ?', (detection_id,))
        conn.commit()
        conn.close()
    
    def clear_all(self):
        """Clear all detection records"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM detections')
        conn.commit()
        conn.close()
