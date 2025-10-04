"""
Security Handler for VIT File Cleansing System
Handles secure file operations, validation, and cleanup
"""

import os
import tempfile
import hashlib
import shutil
from cryptography.fernet import Fernet
from pathlib import Path
import time

class SecurityHandler:
    def __init__(self):
        # Generate encryption key
        self.encryption_key = Fernet.generate_key()
        self.cipher = Fernet(self.encryption_key)
        
        # Create secure temporary directory
        self.temp_dir = tempfile.mkdtemp(prefix='secure_processing_')
        
        # Allowed file extensions
        self.allowed_extensions = {'.pdf', '.docx', '.txt', '.png', '.jpg', '.jpeg', '.xlsx', '.pptx'}
        
        # Maximum file size (50MB)
        self.max_file_size = 50 * 1024 * 1024
    
    def secure_upload(self, uploaded_file) -> str:
        """Securely handle uploaded files"""
        try:
            # Generate secure filename
            file_hash = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
            secure_filename = f"{file_hash}_{uploaded_file.name}"
            
            # Create encrypted temporary file
            temp_path = os.path.join(self.temp_dir, secure_filename)
            
            # Encrypt and store
            with open(temp_path, 'wb') as f:
                encrypted_data = self.cipher.encrypt(uploaded_file.getvalue())
                f.write(encrypted_data)
            
            # Set restrictive permissions
            os.chmod(temp_path, 0o600)
            
            return temp_path
            
        except Exception as e:
            raise Exception(f"Secure upload failed: {str(e)}")
    
    def secure_cleanup(self, file_path: str):
        """Securely delete files"""
        try:
            if os.path.exists(file_path):
                # Overwrite with random data (secure deletion)
                file_size = os.path.getsize(file_path)
                with open(file_path, 'wb') as f:
                    f.write(os.urandom(file_size))
                os.remove(file_path)
        except Exception as e:
            print(f"Secure cleanup failed: {e}")
    
    def cleanup_all(self):
        """Clean up entire temporary directory"""
        try:
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            print(f"Directory cleanup failed: {e}")
    
    def validate_file(self, uploaded_file) -> bool:
        """Validate file for security"""
        try:
            # Check file extension
            file_ext = Path(uploaded_file.name).suffix.lower()
            if file_ext not in self.allowed_extensions:
                return False
            
            # Check file size
            if uploaded_file.size > self.max_file_size:
                return False
            
            # Check for malicious content (basic)
            if self._scan_for_malicious_content(uploaded_file):
                return False
            
            return True
            
        except Exception as e:
            print(f"File validation failed: {e}")
            return False
    
    def _scan_for_malicious_content(self, uploaded_file) -> bool:
        """Basic malicious content detection"""
        try:
            # Check for executable signatures
            file_content = uploaded_file.getvalue()
            if len(file_content) > 1024:
                header = file_content[:1024]
            else:
                header = file_content
            
            # Check for executable signatures
            if b'MZ' in header or b'ELF' in header:  # Executable signatures
                return True
            
            # Check for script signatures
            if b'#!/' in header or b'<script' in header:
                return True
            
            # Check for suspicious patterns
            suspicious_patterns = [
                b'eval(',
                b'exec(',
                b'system(',
                b'shell_exec(',
                b'cmd.exe',
                b'/bin/sh'
            ]
            
            for pattern in suspicious_patterns:
                if pattern in header:
                    return True
            
        except Exception as e:
            print(f"Malicious content scan failed: {e}")
            return False
        
        return False
    
    def create_sandbox(self, file_path: str) -> str:
        """Create secure sandbox for processing"""
        try:
            sandbox_path = os.path.join(self.temp_dir, f"sandbox_{os.path.basename(file_path)}")
            
            # Copy file to sandbox
            shutil.copy2(file_path, sandbox_path)
            
            # Set restrictive permissions
            os.chmod(sandbox_path, 0o600)
            
            return sandbox_path
            
        except Exception as e:
            raise Exception(f"Sandbox creation failed: {str(e)}")
    
    def get_file_hash(self, file_path: str) -> str:
        """Get SHA-256 hash of file"""
        try:
            with open(file_path, 'rb') as f:
                file_content = f.read()
                return hashlib.sha256(file_content).hexdigest()
        except Exception as e:
            print(f"Hash calculation failed: {e}")
            return ""
    
    def verify_file_integrity(self, file_path: str, expected_hash: str) -> bool:
        """Verify file integrity using hash"""
        try:
            actual_hash = self.get_file_hash(file_path)
            return actual_hash == expected_hash
        except Exception as e:
            print(f"Integrity verification failed: {e}")
            return False
    
    def encrypt_file(self, file_path: str) -> str:
        """Encrypt file for secure storage"""
        try:
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            encrypted_data = self.cipher.encrypt(file_data)
            
            encrypted_path = file_path + '.encrypted'
            with open(encrypted_path, 'wb') as f:
                f.write(encrypted_data)
            
            return encrypted_path
            
        except Exception as e:
            raise Exception(f"File encryption failed: {str(e)}")
    
    def decrypt_file(self, encrypted_path: str) -> str:
        """Decrypt file for processing"""
        try:
            with open(encrypted_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.cipher.decrypt(encrypted_data)
            
            decrypted_path = encrypted_path.replace('.encrypted', '_decrypted')
            with open(decrypted_path, 'wb') as f:
                f.write(decrypted_data)
            
            return decrypted_path
            
        except Exception as e:
            raise Exception(f"File decryption failed: {str(e)}")
    
    def get_security_status(self) -> dict:
        """Get security handler status"""
        return {
            'temp_directory': self.temp_dir,
            'encryption_enabled': True,
            'max_file_size': self.max_file_size,
            'allowed_extensions': list(self.allowed_extensions),
            'directory_exists': os.path.exists(self.temp_dir),
            'directory_writable': os.access(self.temp_dir, os.W_OK)
        }
    
    def __del__(self):
        """Cleanup on destruction"""
        try:
            self.cleanup_all()
        except:
            pass
