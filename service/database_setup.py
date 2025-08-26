import mysql.connector
import os
import sys
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utility.DB_connection import DatabaseManager

def main():
    """主函数"""
    print("🚀 启动本地MySQL数据库服务")
    print("=" * 50)
    
    # 创建数据库管理器
    db_manager = DatabaseManager()
    
    # 连接数据库
    if not db_manager.connect():
        return
    
    try:
        # 创建student_info表
        if db_manager.create_student_table():
            # 插入示例数据
            db_manager.insert_sample_data()
            
            # 显示表信息
            db_manager.display_table_info()
            
            print("\n🎉 MySQL数据库服务启动成功!")
            print("💡 提示:")
            print("   - 数据库服务器: localhost")
            print("   - 数据库名: student_db")
            print("   - 表名: student_info")
            print("   - 用户名: root")
            print("   - 可以使用MySQL客户端工具查看数据库")
            print("   - 或者使用Python的mysql-connector-python模块进行进一步操作")
            
    except Exception as e:
        print(f"❌ 发生错误: {e}")
    
    finally:
        # 关闭数据库连接
        db_manager.disconnect()

if __name__ == "__main__":
    main() 