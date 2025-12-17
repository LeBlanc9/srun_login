#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校园网登录分析工具
用于抓取和分析真实的登录请求，帮助完善srun脚本
"""

import requests
import json
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs

class LoginAnalyzer:
    """登录请求分析器"""
    
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def analyze_portal_page(self):
        """分析门户页面，提取关键信息"""
        print(f"正在分析门户页面: {self.base_url}")
        
        try:
            response = self.session.get(self.base_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            print("\n=== 页面分析结果 ===")
            
            # 1. 提取隐藏字段
            print("\n1. 隐藏字段:")
            hidden_fields = {}
            for input_elem in soup.find_all('input', type='hidden'):
                name = input_elem.get('name')
                value = input_elem.get('value', '')
                if name:
                    hidden_fields[name] = value
                    print(f"   {name}: {value}")
            
            # 2. 分析JavaScript文件
            print("\n2. JavaScript文件:")
            js_files = []
            for script in soup.find_all('script', src=True):
                src = script.get('src')
                if src:
                    full_url = urljoin(self.base_url, src)
                    js_files.append(full_url)
                    print(f"   {full_url}")
            
            # 3. 查找表单action
            print("\n3. 表单信息:")
            for form in soup.find_all('form'):
                action = form.get('action', '')
                method = form.get('method', 'GET')
                print(f"   Action: {action}, Method: {method}")
            
            # 4. 分析内联JavaScript
            print("\n4. 内联JavaScript配置:")
            for script in soup.find_all('script'):
                if script.string:
                    # 查找portal配置
                    if 'portal' in script.string:
                        lines = script.string.split('\n')
                        for line in lines:
                            if 'portal' in line and ('=' in line or ':' in line):
                                print(f"   {line.strip()}")
            
            return {
                'hidden_fields': hidden_fields,
                'js_files': js_files,
                'page_content': response.text
            }
            
        except Exception as e:
            print(f"错误: {e}")
            return None
    
    def download_js_files(self, js_files):
        """下载并分析JavaScript文件"""
        print("\n=== JavaScript文件分析 ===")
        
        for js_url in js_files:
            if 'srun' in js_url or 'portal' in js_url or 'main.js' in js_url:
                print(f"\n分析文件: {js_url}")
                try:
                    response = self.session.get(js_url)
                    if response.status_code == 200:
                        js_content = response.text
                        
                        # 查找登录相关的函数和端点
                        login_patterns = [
                            r'login.*?["\']([^"\']*)["\']',
                            r'portal.*?["\']([^"\']*)["\']',
                            r'cgi-bin.*?["\']([^"\']*)["\']',
                            r'ajax.*?url.*?["\']([^"\']*)["\']'
                        ]
                        
                        for pattern in login_patterns:
                            matches = re.findall(pattern, js_content, re.IGNORECASE)
                            if matches:
                                print(f"   找到端点: {matches}")
                        
                        # 保存JS文件用于进一步分析
                        filename = js_url.split('/')[-1]
                        with open(f"js_analysis_{filename}", 'w', encoding='utf-8') as f:
                            f.write(js_content)
                        print(f"   已保存到: js_analysis_{filename}")
                        
                except Exception as e:
                    print(f"   下载失败: {e}")
    
    def test_login_endpoints(self, hidden_fields):
        """测试常见的登录端点"""
        print("\n=== 测试登录端点 ===")
        
        # 常见的深澜系统登录端点
        endpoints = [
            '/cgi-bin/srun_portal',
            '/cgi-bin/rad_user_info',
            '/api/v1/login',
            '/login',
            '/srun_portal',
            '/portal/login'
        ]
        
        test_data = {
            'username': 'test_user',
            'password': 'test_pass',
            **hidden_fields
        }
        
        for endpoint in endpoints:
            url = urljoin(self.base_url, endpoint)
            print(f"\n测试端点: {url}")
            
            try:
                # 测试GET请求
                get_response = self.session.get(url, timeout=5)
                print(f"   GET {get_response.status_code}: {get_response.text[:100]}...")
                
                # 测试POST请求
                post_response = self.session.post(url, data=test_data, timeout=5)
                print(f"   POST {post_response.status_code}: {post_response.text[:100]}...")
                
            except Exception as e:
                print(f"   错误: {e}")
    
    def generate_updated_script(self, analysis_result):
        """根据分析结果生成更新的脚本建议"""
        print("\n=== 脚本更新建议 ===")
        
        if analysis_result:
            hidden_fields = analysis_result['hidden_fields']
            
            print("\n建议的登录参数:")
            for key, value in hidden_fields.items():
                print(f"   '{key}': '{value}',")
            
            print("\n请在srun.py中更新以下内容:")
            print("1. 在auth_params中添加上述参数")
            print("2. 根据测试结果更新login_endpoints列表")
            print("3. 检查下载的JS文件确定正确的登录逻辑")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='校园网登录分析工具')
    parser.add_argument('url', help='校园网登录页面URL')
    parser.add_argument('--download-js', action='store_true', help='下载并分析JavaScript文件')
    parser.add_argument('--test-endpoints', action='store_true', help='测试登录端点')
    
    args = parser.parse_args()
    
    analyzer = LoginAnalyzer(args.url)
    
    # 分析门户页面
    result = analyzer.analyze_portal_page()
    
    if result and args.download_js:
        analyzer.download_js_files(result['js_files'])
    
    if result and args.test_endpoints:
        analyzer.test_login_endpoints(result['hidden_fields'])
    
    if result:
        analyzer.generate_updated_script(result)
    
    print("\n=== 使用说明 ===")
    print("1. 使用浏览器开发者工具抓取真实的登录请求")
    print("2. 运行此分析工具了解页面结构")
    print("3. 根据分析结果更新srun.py中的登录逻辑")
    print("4. 或者直接抓包分析实际的HTTP请求")


if __name__ == '__main__':
    main() 