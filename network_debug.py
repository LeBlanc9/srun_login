#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网络请求调试脚本
"""

import requests
import json
from crypto import SrunCrypto

def debug_challenge_request():
    """调试challenge请求"""
    base_url = 'http://10.0.0.55'
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    print("=== 测试Challenge请求 ===")
    username = "3220232580"
    
    # 多种Challenge请求方式测试
    test_cases = [
        {
            'name': '标准JSONP请求',
            'params': {
                'username': username,
                'ip': '10.107.10.179',
                'callback': 'jQuery',
                '_': str(int(__import__('time').time() * 1000))
            }
        },
        {
            'name': '无回调函数',
            'params': {
                'username': username,
                'ip': '10.107.10.179',
                '_': str(int(__import__('time').time() * 1000))
            }
        },
        {
            'name': '最简请求',
            'params': {
                'username': username
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n--- {test_case['name']} ---")
        try:
            challenge_url = f"{base_url}/cgi-bin/get_challenge"
            response = session.get(challenge_url, params=test_case['params'], timeout=10)
            print(f"状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            print(f"响应内容: {response.text}")
            
            # 尝试解析
            if response.status_code == 200:
                text = response.text.strip()
                if text.startswith('jQuery('):
                    text = text[7:-1]
                try:
                    data = json.loads(text)
                    print(f"解析结果: {data}")
                    if data.get('error') == 'ok':
                        print(f"✓ Challenge获取成功: {data.get('challenge', '')[:20]}...")
                        return data.get('challenge'), data.get('client_ip')
                except:
                    print("JSON解析失败")
        except Exception as e:
            print(f"请求失败: {e}")
    
    return None, None

def debug_login_request():
    """调试登录请求"""
    print("\n=== 测试登录请求格式 ===")
    
    crypto = SrunCrypto()
    
    # 模拟数据
    username = "test_user"
    password = "test_pass"
    token = "test_token_123"
    ac_id = "8"
    ip = "10.107.10.179"
    
    # 生成加密参数
    hmd5_password = crypto.hmac_md5(password, token)
    info = crypto.create_info_string(username, password, ip, ac_id, token)
    chksum = crypto.create_chksum(token, username, hmd5_password, ac_id, ip, info)
    
    print(f"HMAC-MD5密码: {hmd5_password}")
    print(f"Info长度: {len(info)}")
    print(f"Chksum: {chksum}")
    
    # 测试不同的数据格式
    data_formats = [
        {
            'name': '标准表单格式',
            'data': {
                'action': 'login',
                'username': username,
                'password': '{MD5}' + hmd5_password,
                'ac_id': ac_id,
                'ip': ip,
                'chksum': chksum,
                'info': info,
                'n': '200',
                'type': '1',
                'os': 'Mac OS X',
                'name': 'macOS',
                'double_stack': '0'
            }
        },
        {
            'name': '简化格式',
            'data': {
                'action': 'login',
                'username': username,
                'password': '{MD5}' + hmd5_password,
                'ac_id': ac_id,
                'ip': ip,
                'chksum': chksum,
                'info': '',  # 空info测试
                'n': '200',
                'type': '1'
            }
        }
    ]
    
    for fmt in data_formats:
        print(f"\n--- {fmt['name']} ---")
        print(f"参数数量: {len(fmt['data'])}")
        for key, value in fmt['data'].items():
            if key == 'password':
                print(f"  {key}: ***hidden***")
            elif key == 'info' and len(str(value)) > 50:
                print(f"  {key}: {str(value)[:50]}...")
            else:
                print(f"  {key}: {value}")

if __name__ == '__main__':
    debug_challenge_request()
    debug_login_request() 