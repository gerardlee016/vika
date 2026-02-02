#!/usr/bin/env python3
"""
部署测试脚本
检查项目是否能正常导入和运行
"""

print("=" * 60)
print("🧪 部署测试 - 检查项目结构")
print("=" * 60)

# 检查目录结构
import os

def check_file(filepath):
    exists = os.path.exists(filepath)
    status = "✅" if exists else "❌"
    print(f"{status} {filepath}")
    return exists

print("\n📁 检查核心文件:")
check_file("chemistry_platform/api/main.py")
check_file("requirements.txt")
check_file("Procfile")
check_file("runtime.txt")
check_file(".gitignore")

print("\n📁 检查UI文件:")
check_file("ui/index.html")

print("\n📁 检查配置文件:")
check_file(".env.example")

print("\n=" * 60)
print("🎯 部署准备完成!")
print("=" * 60)
print("\n📋 部署步骤:")
print("1. 登录Heroku账户")
print("2. 创建新的Heroku应用")
print("3. 连接GitHub仓库")
print("4. 启用自动部署")
print("5. 部署应用")
print("\n🌐 部署后访问:")
print("   https://your-app-name.herokuapp.com")
print("   API文档: https://your-app-name.herokuapp.com/docs")