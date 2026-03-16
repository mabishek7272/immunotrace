import serial
import serial.tools.list_ports
import time

class DeviceManager:
    def __init__(self, baud_rate=115200, timeout=2):
        self.baud_rate = baud_rate
        self.timeout = timeout
        self.serial_connection = None
        self.is_connected = False
        self.is_simulation = False

    def scan_and_connect(self) -> bool:
        """Scan available COM ports and attempt handshake."""
        ports = serial.tools.list_ports.comports()
        
        for port in ports:
            try:
                # Attempt to open serial port
                ser = serial.Serial(port.device, self.baud_rate, timeout=self.timeout)
                # Give ESP32 a moment to reset upon connection
                time.sleep(1.5)
                
                # Send a handshake initiation (optional, depends on ESP32 firmware)
                # ser.write(b'HELLO\n')
                
                # Listen for the IMMONOTRACE_DEVICE handshake
                start_time = time.time()
                while time.time() - start_time < self.timeout:
                    if ser.in_waiting:
                        line = ser.readline().decode('utf-8', errors='ignore').strip()
                        if "IMMONOTRACE_DEVICE" in line:
                            self.serial_connection = ser
                            self.is_connected = True
                            return True
                
                # If handshake failed, close the port and try the next one
                ser.close()
            except Exception as e:
                print(f"Error checking port {port.device}: {e}")
                pass
                
        self.is_connected = False
        return False
        
    def enable_simulation(self):
        """Fallback to simulation mode if no device is found."""
        self.is_simulation = True
        self.is_connected = True # Treat simulation as 'connected' for app logic
        
    def read_vitals(self):
        """Read a line of vitals from the serial device."""
        if not self.is_connected or self.is_simulation:
            return None
            
        try:
            if self.serial_connection and self.serial_connection.in_waiting:
                line = self.serial_connection.readline().decode('utf-8', errors='ignore').strip()
                # Expected format: "HR:78,SpO2:97,Temp:36.6,Optical:1200"
                # (Can be customized based on exact ESP32 output)
                return line
        except Exception as e:
            print(f"Serial read error: {e}")
            self.disconnect()
            
        return None
        
    def disconnect(self):
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
        self.is_connected = False
        self.serial_connection = None
