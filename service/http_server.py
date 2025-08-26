import json
import urllib.parse
import mysql.connector
from http.server import HTTPServer, BaseHTTPRequestHandler
import logging
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utility.http_connection import StudentAPI

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Test@666',
    'database': 'student_db'
}

student_api = StudentAPI(DB_CONFIG, logger=logger)

class StudentHTTPRequestHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status_code=200, content_type='application/json'):
        """设置HTTP响应头"""
        self.send_response(status_code)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def _send_json_response(self, data, status_code=200):
        """发送JSON响应"""
        self._set_headers(status_code)
        
        # 自定义JSON编码器处理datetime对象
        class DateTimeEncoder(json.JSONEncoder):
            def default(self, obj):
                if hasattr(obj, 'isoformat'):
                    return obj.isoformat()
                return super().default(obj)
        
        response = json.dumps(data, ensure_ascii=False, indent=2, cls=DateTimeEncoder)
        self.wfile.write(response.encode('utf-8'))
    
    def _parse_json_body(self):
        """解析JSON请求体"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                body = self.rfile.read(content_length)
                return json.loads(body.decode('utf-8'))
            return {}
        except Exception as e:
            logger.error(f"解析JSON请求体失败: {e}")
            return {}
    
    def _parse_url_params(self):
        """解析URL参数"""
        parsed_url = urllib.parse.urlparse(self.path)
        return urllib.parse.parse_qs(parsed_url.query)
    
    def do_OPTIONS(self):
        """处理预检请求"""
        self._set_headers()
    
    def do_GET(self):
        """处理GET请求"""
        try:
            parsed_url = urllib.parse.urlparse(self.path)
            path = parsed_url.path
            
            # API首页
            if path == '/':
                response_data = {
                    'message': '学生信息管理API服务',
                    'version': '1.0.0',
                    'endpoints': {
                        'GET /api/students': '获取所有学生信息',
                        'GET /api/students/<id>': '根据ID获取学生信息',
                        'POST /api/students': '添加新学生',
                        'PUT /api/students/<id>': '更新学生信息',
                        'DELETE /api/students/<id>': '删除学生',
                        'GET /api/students/search?keyword=<keyword>': '搜索学生'
                    }
                }
                self._send_json_response(response_data)
                return
            
            # 获取所有学生
            if path == '/api/students':
                result = student_api.get_all_students()
                status_code = 200 if result['success'] else 500
                self._send_json_response(result, status_code)
                return
            
            # 搜索学生
            if path == '/api/students/search':
                params = self._parse_url_params()
                keyword = params.get('keyword', [''])[0]
                
                if not keyword:
                    error_response = {
                        'success': False,
                        'error': 'Missing keyword',
                        'message': '请提供搜索关键词'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                result = student_api.search_students(keyword)
                status_code = 200 if result['success'] else 400
                self._send_json_response(result, status_code)
                return
            
            # 获取特定学生
            if path.startswith('/api/students/') and path.count('/') == 3:
                try:
                    student_id = int(path.split('/')[-1])
                    result = student_api.get_student_by_id(student_id)
                    status_code = 200 if result['success'] else 404
                    self._send_json_response(result, status_code)
                    return
                except ValueError:
                    error_response = {
                        'success': False,
                        'error': 'Invalid student ID',
                        'message': '学生ID必须是数字'
                    }
                    self._send_json_response(error_response, 400)
                    return
            
            # 404 - 路径不存在
            error_response = {
                'success': False,
                'error': 'Not found',
                'message': '请求的资源不存在'
            }
            self._send_json_response(error_response, 404)
            
        except Exception as e:
            logger.error(f"GET请求处理失败: {e}")
            error_response = {
                'success': False,
                'error': 'Internal server error',
                'message': '服务器内部错误'
            }
            self._send_json_response(error_response, 500)
    
    def do_POST(self):
        """处理POST请求"""
        try:
            path = urllib.parse.urlparse(self.path).path
            
            # 添加新学生
            if path == '/api/students':
                data = self._parse_json_body()
                
                if not data:
                    error_response = {
                        'success': False,
                        'error': 'No data provided',
                        'message': '请提供学生信息'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                name = data.get('name')
                age = data.get('age')
                
                if not name or not age:
                    error_response = {
                        'success': False,
                        'error': 'Missing required fields',
                        'message': '请提供学生姓名和年龄'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                # 转换年龄为整数
                try:
                    age = int(age)
                except (ValueError, TypeError):
                    error_response = {
                        'success': False,
                        'error': 'Invalid age format',
                        'message': '年龄必须是数字'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                result = student_api.add_student(name, age)
                status_code = 201 if result['success'] else 400
                self._send_json_response(result, status_code)
                return
            
            # 404 - 路径不存在
            error_response = {
                'success': False,
                'error': 'Not found',
                'message': '请求的资源不存在'
            }
            self._send_json_response(error_response, 404)
            
        except Exception as e:
            logger.error(f"POST请求处理失败: {e}")
            error_response = {
                'success': False,
                'error': 'Internal server error',
                'message': '服务器内部错误'
            }
            self._send_json_response(error_response, 500)
    
    def do_PUT(self):
        """处理PUT请求"""
        try:
            path = urllib.parse.urlparse(self.path).path
            
            # 更新学生信息
            if path.startswith('/api/students/') and path.count('/') == 3:
                try:
                    student_id = int(path.split('/')[-1])
                except ValueError:
                    error_response = {
                        'success': False,
                        'error': 'Invalid student ID',
                        'message': '学生ID必须是数字'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                data = self._parse_json_body()
                
                if not data:
                    error_response = {
                        'success': False,
                        'error': 'No data provided',
                        'message': '请提供要更新的信息'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                name = data.get('name')
                age = data.get('age')
                
                # 转换年龄为整数（如果提供）
                if age is not None:
                    try:
                        age = int(age)
                    except (ValueError, TypeError):
                        error_response = {
                            'success': False,
                            'error': 'Invalid age format',
                            'message': '年龄必须是数字'
                        }
                        self._send_json_response(error_response, 400)
                        return
                
                result = student_api.update_student(student_id, name, age)
                status_code = 200 if result['success'] else 400
                self._send_json_response(result, status_code)
                return
            
            # 404 - 路径不存在
            error_response = {
                'success': False,
                'error': 'Not found',
                'message': '请求的资源不存在'
            }
            self._send_json_response(error_response, 404)
            
        except Exception as e:
            logger.error(f"PUT请求处理失败: {e}")
            error_response = {
                'success': False,
                'error': 'Internal server error',
                'message': '服务器内部错误'
            }
            self._send_json_response(error_response, 500)
    
    def do_DELETE(self):
        """处理DELETE请求"""
        try:
            path = urllib.parse.urlparse(self.path).path
            
            # 删除学生
            if path.startswith('/api/students/') and path.count('/') == 3:
                try:
                    student_id = int(path.split('/')[-1])
                except ValueError:
                    error_response = {
                        'success': False,
                        'error': 'Invalid student ID',
                        'message': '学生ID必须是数字'
                    }
                    self._send_json_response(error_response, 400)
                    return
                
                result = student_api.delete_student(student_id)
                status_code = 200 if result['success'] else 404
                self._send_json_response(result, status_code)
                return
            
            # 404 - 路径不存在
            error_response = {
                'success': False,
                'error': 'Not found',
                'message': '请求的资源不存在'
            }
            self._send_json_response(error_response, 404)
            
        except Exception as e:
            logger.error(f"DELETE请求处理失败: {e}")
            error_response = {
                'success': False,
                'error': 'Internal server error',
                'message': '服务器内部错误'
            }
            self._send_json_response(error_response, 500)
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        logger.info(f"{self.address_string()} - {format % args}")

def run_server(port=8080):
    """启动HTTP服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, StudentHTTPRequestHandler)
    
    print("🚀 启动学生信息管理HTTP服务")
    print("=" * 50)
    print("📋 API端点:")
    print("  GET  /                    - API信息")
    print("  GET  /api/students         - 获取所有学生")
    print("  GET  /api/students/<id>    - 获取指定学生")
    print("  POST /api/students         - 添加新学生")
    print("  PUT  /api/students/<id>    - 更新学生信息")
    print("  DELETE /api/students/<id>  - 删除学生")
    print("  GET  /api/students/search  - 搜索学生")
    print("=" * 50)
    print(f"🌐 服务地址: http://localhost:{port}")
    print(f"📖 API文档: http://localhost:{port}")
    print("=" * 50)
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 服务器已停止")
        httpd.server_close()

if __name__ == '__main__':
    run_server() 