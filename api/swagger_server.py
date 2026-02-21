#!/usr/bin/env python3
"""
Swagger UI Server для API документации
"""

from flask import Flask, send_from_directory
import os

app = Flask(__name__)

# Serve Swagger UI static files
@app.route('/docs/<path:filename>')
def serve_swagger_ui(filename):
    """Serve Swagger UI files"""
    swagger_dir = '/app/swagger-ui'
    return send_from_directory(swagger_dir, filename)

@app.route('/docs')
def swagger_ui():
    """Swagger UI page"""
    return '''
<!DOCTYPE html>
<html>
<head>
    <title>AI Content OS API Documentation</title>
    <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui.css" />
    <style>
        html { box-sizing: border-box; overflow: -moz-scrollbars-vertical; overflow-y: scroll; }
        *, *:before, *:after { box-sizing: inherit; }
        body { margin:0; background: #fafafa; }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui-bundle.js"></script>
    <script src="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui-standalone-preset.js"></script>
    <script>
        window.onload = function() {
            const ui = SwaggerUIBundle({
                url: "/api/openapi.json",
                dom_id: '#swagger-ui',
                deepLinking: true,
                presets: [
                    SwaggerUIBundle.presets.apis,
                    SwaggerUIStandalonePreset
                ],
                plugins: [
                    SwaggerUIBundle.plugins.DownloadUrl
                ],
                layout: "StandaloneLayout"
            });
        };
    </script>
</body>
</html>
    '''

@app.route('/api/openapi.json')
def openapi_json():
    """Generate OpenAPI JSON from YAML"""
    import yaml
    import json
    
    try:
        with open('/app/docs/openapi.yaml', 'r') as f:
            spec = yaml.safe_load(f)
        return json.dumps(spec, indent=2)
    except:
        return {"error": "OpenAPI spec not found"}, 404

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {"status": "healthy"}, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5004, debug=False)
