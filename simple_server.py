"""
Servidor simple para visualizar el dashboard sin dependencias.
Solo sirve el HTML estático con datos de ejemplo.
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

class DashboardHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/dashboard':
            self.path = '/templates/dashboard.html'
        return super().do_GET()

if __name__ == '__main__':
    os.chdir('/Users/jonathanreyes/Documents/Analytic_Dashboard')
    port = 8080
    server = HTTPServer(('localhost', port), DashboardHandler)
    print(f"🚀 Dashboard disponible en: http://localhost:{port}")
    print(f"📊 Presiona Ctrl+C para detener el servidor")
    server.serve_forever()
