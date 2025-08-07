import mysql.connector
import logging

class StudentAPI:
    def __init__(self, db_config, logger=logging.getLogger(__name__)):
        self.db_config = db_config
        self.logger = logger
    
    def get_connection(self):
        try:
            return mysql.connector.connect(**self.db_config)
        except mysql.connector.Error as e:
            self.logger.error(f"数据库连接失败: {e}")
            raise
    
    def get_all_students(self):
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM student_info ORDER BY student_id")
            students = cursor.fetchall()
            cursor.close()
            conn.close()
            return {
                'success': True,
                'data': students,
                'count': len(students),
                'message': f'成功获取 {len(students)} 条学生记录'
            }
        except Exception as e:
            self.logger.error(f"获取学生信息失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '获取学生信息失败'
            }
    
    def get_student_by_id(self, student_id):
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM student_info WHERE student_id = %s", (student_id,))
            student = cursor.fetchone()
            cursor.close()
            conn.close()
            if student:
                return {
                    'success': True,
                    'data': student,
                    'message': '成功获取学生信息'
                }
            else:
                return {
                    'success': False,
                    'error': 'Student not found',
                    'message': f'未找到ID为 {student_id} 的学生'
                }
        except Exception as e:
            self.logger.error(f"获取学生信息失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '获取学生信息失败'
            }
    
    def add_student(self, name, age):
        try:
            if not name or not name.strip():
                return {
                    'success': False,
                    'error': 'Invalid name',
                    'message': '学生姓名不能为空'
                }
            if not isinstance(age, int) or age <= 0 or age > 150:
                return {
                    'success': False,
                    'error': 'Invalid age',
                    'message': '学生年龄必须是1-150之间的整数'
                }
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO student_info (student_name, student_age) 
                VALUES (%s, %s)
            """, (name.strip(), age))
            conn.commit()
            student_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return {
                'success': True,
                'data': {
                    'student_id': student_id,
                    'student_name': name.strip(),
                    'student_age': age
                },
                'message': f'成功添加学生: {name.strip()}'
            }
        except Exception as e:
            self.logger.error(f"添加学生失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '添加学生失败'
            }
    
    def update_student(self, student_id, name=None, age=None):
        try:
            if name is not None and (not name or not name.strip()):
                return {
                    'success': False,
                    'error': 'Invalid name',
                    'message': '学生姓名不能为空'
                }
            if age is not None and (not isinstance(age, int) or age <= 0 or age > 150):
                return {
                    'success': False,
                    'error': 'Invalid age',
                    'message': '学生年龄必须是1-150之间的整数'
                }
            conn = self.get_connection()
            cursor = conn.cursor()
            update_parts = []
            params = []
            if name is not None:
                update_parts.append("student_name = %s")
                params.append(name.strip())
            if age is not None:
                update_parts.append("student_age = %s")
                params.append(age)
            if not update_parts:
                return {
                    'success': False,
                    'error': 'No update data',
                    'message': '没有提供要更新的信息'
                }
            params.append(student_id)
            query = f"UPDATE student_info SET {', '.join(update_parts)} WHERE student_id = %s"
            cursor.execute(query, params)
            conn.commit()
            if cursor.rowcount > 0:
                cursor.close()
                conn.close()
                return {
                    'success': True,
                    'data': {'student_id': student_id},
                    'message': f'成功更新学生ID {student_id} 的信息'
                }
            else:
                cursor.close()
                conn.close()
                return {
                    'success': False,
                    'error': 'Student not found',
                    'message': f'未找到ID为 {student_id} 的学生'
                }
        except Exception as e:
            self.logger.error(f"更新学生信息失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '更新学生信息失败'
            }
    
    def delete_student(self, student_id):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM student_info WHERE student_id = %s", (student_id,))
            conn.commit()
            if cursor.rowcount > 0:
                cursor.close()
                conn.close()
                return {
                    'success': True,
                    'data': {'student_id': student_id},
                    'message': f'成功删除学生ID {student_id}'
                }
            else:
                cursor.close()
                conn.close()
                return {
                    'success': False,
                    'error': 'Student not found',
                    'message': f'未找到ID为 {student_id} 的学生'
                }
        except Exception as e:
            self.logger.error(f"删除学生失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '删除学生失败'
            }
    
    def search_students(self, keyword):
        try:
            if not keyword or not keyword.strip():
                return {
                    'success': False,
                    'error': 'Invalid keyword',
                    'message': '搜索关键词不能为空'
                }
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT * FROM student_info 
                WHERE student_name LIKE %s 
                ORDER BY student_id
            """, (f"%{keyword.strip()}%",))
            students = cursor.fetchall()
            cursor.close()
            conn.close()
            return {
                'success': True,
                'data': students,
                'count': len(students),
                'message': f'搜索关键词 "{keyword.strip()}" 找到 {len(students)} 条记录'
            }
        except Exception as e:
            self.logger.error(f"搜索学生失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '搜索学生失败'
            }