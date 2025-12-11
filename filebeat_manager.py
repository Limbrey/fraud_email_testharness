import subprocess
import os

class FilebeatManager:
    """Manages Filebeat configuration and service status."""
    
    CONFIG_PATH = '/etc/filebeat/filebeat.yml'
    
    def get_config(self) -> str:
        """Read current Filebeat configuration."""
        try:
            with open(self.CONFIG_PATH, 'r') as f:
                return f.read()
        except Exception as e:
            return f"# Error reading config: {str(e)}"
    
    def save_config(self, config_content: str) -> bool:
        """Save new Filebeat configuration."""
        try:
            # Use sudo tee to write to the file as root
            process = subprocess.run(
                ['sudo', 'tee', self.CONFIG_PATH],
                input=config_content,
                text=True,
                capture_output=True,
                check=True
            )
            print(f"Config saved successfully. Output: {process.stdout[:100]}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error saving config (CalledProcessError): {e}")
            print(f"Return code: {e.returncode}")
            print(f"Stdout: {e.stdout}")
            print(f"Stderr: {e.stderr}")
            return False
        except Exception as e:
            print(f"Error saving config (Exception): {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_status(self) -> dict:
        """Check Filebeat service status."""
        try:
            # Check if running
            result = subprocess.run(['systemctl', 'is-active', 'filebeat'], 
                                   capture_output=True, text=True)
            is_running = result.stdout.strip() == 'active'
            
            return {
                'installed': True,
                'running': is_running
            }
        except Exception:
            return {'installed': False, 'running': False}
    
    def control_service(self, action: str) -> bool:
        """Control Filebeat service (start/stop/restart)."""
        if action not in ['start', 'stop', 'restart']:
            return False
            
        try:
            subprocess.run(['sudo', 'systemctl', action, 'filebeat'], check=True)
            return True
        except subprocess.CalledProcessError:
            return False
