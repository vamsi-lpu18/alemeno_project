import uvicorn
import socket
import sys
import os

def is_port_in_use(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return False
        except socket.error:
            return True

def start_server(host: str = None, port: int = None):
    host = host or os.getenv("HOST", "0.0.0.0")
    port = int(port or os.getenv("PORT", "8001"))
    try:
        if is_port_in_use(host, port):
            print(f"Warning: Port {port} on {host} appears to be in use.")
        print(f"Starting server at http://{host}:{port}")
        print("Press CTRL+C to stop the server")
        uvicorn.run(
            "loan_api:app",
            host=host,
            port=port,
            reload=True,
            log_level="info"
        )
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
