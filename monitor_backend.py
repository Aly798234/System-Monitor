import time
import psutil
class SystemMonitor:
    def __init__(self):
        """Initialize the monitor"""
        self.cpu_usage = 0.0
        self.mem_usage = 0.0
        self.disk_usage = 0.0
        # Network tracking - Use TOTAL instead of per-interface
        self.last_net_io = psutil.net_io_counters()
        self.last_net_time = time.time()
        # Track totals from start
        self.start_bytes_sent = self.last_net_io.bytes_sent
        self.start_bytes_recv = self.last_net_io.bytes_recv
        print(f"✓ Network monitoring initialized")
        print(f"  Initial download: {self.start_bytes_recv / (1024**3):.3f} GB")
        print(f"  Initial upload: {self.start_bytes_sent / (1024**3):.3f} GB")
        psutil.cpu_percent(interval=0.1)
    def get_usage(self):
        """
        Get CPU, memory, and disk usage
        Returns:
            tuple: (cpu_percent, mem_percent, disk_percent)
        """
        try:
            self.cpu_usage = psutil.cpu_percent(interval=0)
            memory = psutil.virtual_memory().percent
            self.mem_usage = psutil.virtual_memory().percent

            # Try different disk paths based on OS
            try:
                self.disk_usage = psutil.disk_usage('/').percent
            except:
                try:
                    self.disk_usage = psutil.disk_usage('C:\\').percent
                except:
                    self.disk_usage = 0.0

            return self.cpu_usage, self.mem_usage, self.disk_usage

        except Exception as e:
            print(f"Error in get_usage: {e}")
            return 0.0, 0.0, 0.0

    def get_network_usage(self):
        """
        Get network usage (download/upload speeds in Mbps)
        Uses TOTAL system network (all interfaces combined)
        
        Returns:
            tuple: (download_mbps, upload_mbps, total_sent_gb, total_recv_gb)
        """
        try:
            # Get current total network stats (all interfaces)
            current_net_io = psutil.net_io_counters()
            current_time = time.time()

            # Calculate time difference
            time_diff = current_time - self.last_net_time

            # Avoid division by zero
            if time_diff <= 0.01:
                time_diff = 0.01

            # Calculate bytes transferred since last check
            bytes_sent_diff = current_net_io.bytes_sent - self.last_net_io.bytes_sent
            bytes_recv_diff = current_net_io.bytes_recv - self.last_net_io.bytes_recv

            # Ensure no negative values (can happen if network resets)
            bytes_sent_diff = max(0, bytes_sent_diff)
            bytes_recv_diff = max(0, bytes_recv_diff)

            # Calculate speeds in Mbps (Megabits per second)
            # Formula: (bytes/sec) * 8 bits/byte / (1024*1024) = Mbps
            upload_mbps = (bytes_sent_diff / time_diff) * 8 / (1024 * 1024)
            download_mbps = (bytes_recv_diff / time_diff) * 8 / (1024 * 1024)

            # Calculate totals since app started (in GB)
            total_sent_gb = (current_net_io.bytes_sent - self.start_bytes_sent) / (1024 ** 3)
            total_recv_gb = (current_net_io.bytes_recv - self.start_bytes_recv) / (1024 ** 3)

            # Update last values
            self.last_net_io = current_net_io
            self.last_net_time = current_time

            # Ensure no negative values
            upload_mbps = max(0, upload_mbps)
            download_mbps = max(0, download_mbps)
            total_sent_gb = max(0, total_sent_gb)
            total_recv_gb = max(0, total_recv_gb)

            return download_mbps, upload_mbps, total_sent_gb, total_recv_gb

        except Exception as e:
            print(f"Network error: {e}")
            return 0.0, 0.0, 0.0, 0.0

    def get_disk_info(self):
        """
        Get detailed disk information
        Returns:
            dict
        """
        try:
            disk_info = {
                'partitions': [],
                'total_disks': 0
            }

            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info['partitions'].append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'filesystem': partition.fstype,
                        'total_gb': round(usage.total / (1024 ** 3), 2),
                        'used_gb': round(usage.used / (1024 ** 3), 2),
                        'free_gb': round(usage.free / (1024 ** 3), 2),
                        'percent': usage.percent
                    })
                except (PermissionError, OSError):
                    continue

            disk_info['total_disks'] = len(disk_info['partitions'])
            return disk_info

        except Exception as e:
            print(f"Disk info error: {e}")
            return {'partitions': [], 'total_disks': 0}

    def get_detailed_info(self):
        """
        Get detailed system info
        Returns:
            dict
        """
        try:
            cpu_freq = psutil.cpu_freq()
            mem = psutil.virtual_memory()

            return {
                'cpu': {
                    'percent': psutil.cpu_percent(interval=0.1),
                    'physical_cores': psutil.cpu_count(logical=False),
                    'logical_cores': psutil.cpu_count(logical=True),
                    'frequency_current': cpu_freq.current if cpu_freq else 0
                },
                'memory': {
                    'percent': mem.percent,
                    'total_gb': mem.total / (1024 ** 3),
                    'available_gb': mem.available / (1024 ** 3),
                    'used_gb': mem.used / (1024 ** 3)
                },
                'disk': self.get_disk_info()
            }
        except Exception as e:
            print(f"Detailed info error: {e}")
            return {}


def main():
    """Test the monitor"""
    print("=" * 70)
    print("System Monitor Backend - Network Test")
    print("=" * 70)
    print()
    monitor = SystemMonitor()
    for i in range(20):
        # Get usage
        cpu, mem, disk = monitor.get_usage()
        down_mbps, up_mbps, total_down_gb, total_up_gb = monitor.get_network_usage()
        # Show status
        status = "IDLE"
        if down_mbps + up_mbps > 1:
            status = "LIGHT"
        if down_mbps + up_mbps > 10:
            status = "ACTIVE"
        if down_mbps + up_mbps > 50:
            status = "HEAVY"
        print(f"[{i+1:2d}/20] CPU: {cpu:5.1f}% | RAM: {mem:5.1f}% | Disk: {disk:5.1f}%")
        print(f"        Network: ↓ {down_mbps:6.2f} Mbps | ↑ {up_mbps:6.2f} Mbps [{status}]")
        print(f"        Total:   ↓ {total_down_gb:6.3f} GB   | ↑ {total_up_gb:6.3f} GB")
        print()
        time.sleep(0.5)
    print("=" * 70)
if __name__ == "__main__":
    main()