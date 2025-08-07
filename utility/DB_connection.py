import mysql.connector

class DatabaseManager:
    def __init__(self, host="localhost", user="root", password="Test@666", database="student_db"):
        """初始化数据库管理器"""
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        
    def connect(self):
        """连接到数据库"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            print(f"✅ 成功连接到MySQL服务器: {self.host}")
            cursor = self.connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            cursor.execute(f"USE {self.database}")
            self.connection.commit()
            print(f"✅ 成功创建/使用数据库: {self.database}")
            return True
        except mysql.connector.Error as e:
            print(f"❌ 连接数据库失败: {e}")
            return False
    
    def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            self.connection.close()
            print("🔌 数据库连接已关闭")
    
    def create_student_table(self):
        """创建student_info表"""
        if not self.connection:
            print("❌ 数据库未连接")
            return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = %s AND table_name = 'student_info'
            """, (self.database,))
            table_exists = cursor.fetchone()[0] > 0
            if table_exists:
                print("📋 student_info表已存在")
                return True
            else:
                cursor.execute("""
                    CREATE TABLE student_info (
                        student_id INT AUTO_INCREMENT PRIMARY KEY,
                        student_name VARCHAR(100) NOT NULL,
                        student_age INT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                self.connection.commit()
                print("✅ student_info表创建成功")
                print("📊 表结构:")
                print("   - Student ID (INT, PRIMARY KEY, AUTO_INCREMENT)")
                print("   - Student Name (VARCHAR(100), NOT NULL)")
                print("   - Student Age (INT, NOT NULL)")
                print("   - Created At (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)")
                return True
        except mysql.connector.Error as e:
            print(f"❌ 创建表失败: {e}")
            return False
    
    def insert_sample_data(self):
        """插入示例数据"""
        if not self.connection:
            print("❌ 数据库未连接")
            return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM student_info")
            count = cursor.fetchone()[0]
            if count > 0:
                print(f"📊 表中已有 {count} 条记录")
                return True
            sample_students = [
                ("张三", 20),
                ("李四", 19),
                ("王五", 21),
                ("赵六", 18),
                ("钱七", 22)
            ]
            cursor.executemany("""
                INSERT INTO student_info (student_name, student_age) 
                VALUES (%s, %s)
            """, sample_students)
            self.connection.commit()
            print(f"✅ 成功插入 {len(sample_students)} 条示例数据")
            return True
        except mysql.connector.Error as e:
            print(f"❌ 插入数据失败: {e}")
            return False
    
    def display_table_info(self):
        """显示表信息"""
        if not self.connection:
            print("❌ 数据库未连接")
            return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("DESCRIBE student_info")
            columns = cursor.fetchall()
            print("\n📋 student_info表结构:")
            print("-" * 50)
            for col in columns:
                field_name = col[0]
                field_type = col[1]
                is_null = "NOT NULL" if col[2] == "NO" else "NULL"
                key = "PRIMARY KEY" if col[3] == "PRI" else ""
                default = f"DEFAULT {col[4]}" if col[4] else ""
                print(f"  {field_name} ({field_type}) - {is_null} {key} {default}".strip())
            cursor.execute("SELECT COUNT(*) FROM student_info")
            count = cursor.fetchone()[0]
            print(f"\n📊 总记录数: {count}")
            if count > 0:
                cursor.execute("SELECT * FROM student_info LIMIT 5")
                records = cursor.fetchall()
                print("\n📝 前5条记录:")
                print("-" * 50)
                print(f"{'ID':<5} {'姓名':<10} {'年龄':<5} {'创建时间'}")
                print("-" * 50)
                for record in records:
                    print(f"{record[0]:<5} {record[1]:<10} {record[2]:<5} {record[3]}")
            return True
        except mysql.connector.Error as e:
            print(f"❌ 获取表信息失败: {e}")
            return False