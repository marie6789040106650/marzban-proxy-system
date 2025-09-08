#!/usr/bin/env python3
"""
最简SOCKS5代理服务器
用途: 在VPS上提供SOCKS5代理服务，供Mac客户端使用
"""

import socket
import threading
import struct
import logging
from typing import Optional, Tuple

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SOCKS5Server:
    def __init__(self, host: str = '0.0.0.0', port: int = 1080):
        self.host = host
        self.port = port
        self.server_socket: Optional[socket.socket] = None

    def start(self):
        """启动SOCKS5代理服务器"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(100)
            logger.info(f"SOCKS5代理服务器启动成功: {self.host}:{self.port}")
            
            while True:
                client_socket, client_address = self.server_socket.accept()
                logger.info(f"新连接: {client_address}")
                thread = threading.Thread(
                    target=self.handle_client, 
                    args=(client_socket, client_address)
                )
                thread.daemon = True
                thread.start()
                
        except Exception as e:
            logger.error(f"服务器启动失败: {e}")
        finally:
            if self.server_socket:
                self.server_socket.close()

    def handle_client(self, client_socket: socket.socket, client_address: Tuple[str, int]):
        """处理客户端连接"""
        try:
            # SOCKS5握手阶段
            if not self.socks5_handshake(client_socket):
                return
            
            # SOCKS5连接请求阶段
            target_socket = self.handle_connect_request(client_socket)
            if not target_socket:
                return
            
            # 数据转发阶段
            self.relay_data(client_socket, target_socket)
            
        except Exception as e:
            logger.error(f"处理客户端 {client_address} 时出错: {e}")
        finally:
            client_socket.close()

    def socks5_handshake(self, client_socket: socket.socket) -> bool:
        """SOCKS5握手协议"""
        try:
            # 读取客户端握手请求
            data = client_socket.recv(256)
            if len(data) < 3:
                return False
            
            version, nmethods = data[0], data[1]
            if version != 5:
                return False
            
            # 响应：选择无认证方法 (0x00)
            client_socket.send(b'\x05\x00')
            return True
            
        except Exception as e:
            logger.error(f"握手失败: {e}")
            return False

    def handle_connect_request(self, client_socket: socket.socket) -> Optional[socket.socket]:
        """处理SOCKS5连接请求"""
        try:
            # 读取连接请求
            data = client_socket.recv(4)
            if len(data) != 4:
                return None
            
            version, cmd, rsv, atyp = data
            if version != 5 or cmd != 1:  # 只支持CONNECT命令
                client_socket.send(b'\x05\x07\x00\x01\x00\x00\x00\x00\x00\x00')  # 不支持的命令
                return None
            
            # 解析目标地址
            target_host, target_port = self.parse_address(client_socket, atyp)
            if not target_host or not target_port:
                client_socket.send(b'\x05\x04\x00\x01\x00\x00\x00\x00\x00\x00')  # 主机不可达
                return None
            
            # 连接目标服务器
            target_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            target_socket.settimeout(10)
            
            try:
                target_socket.connect((target_host, target_port))
                logger.info(f"成功连接目标: {target_host}:{target_port}")
                
                # 发送成功响应
                response = struct.pack('!BBBB', 5, 0, 0, 1)  # VER REP RSV ATYP
                response += socket.inet_aton('0.0.0.0')      # 绑定地址
                response += struct.pack('!H', 0)            # 绑定端口
                client_socket.send(response)
                
                return target_socket
                
            except Exception as e:
                logger.error(f"连接目标失败 {target_host}:{target_port}: {e}")
                client_socket.send(b'\x05\x05\x00\x01\x00\x00\x00\x00\x00\x00')  # 连接拒绝
                target_socket.close()
                return None
                
        except Exception as e:
            logger.error(f"处理连接请求失败: {e}")
            return None

    def parse_address(self, client_socket: socket.socket, atyp: int) -> Tuple[Optional[str], Optional[int]]:
        """解析目标地址"""
        try:
            if atyp == 1:  # IPv4
                addr_data = client_socket.recv(6)
                if len(addr_data) != 6:
                    return None, None
                host = socket.inet_ntoa(addr_data[:4])
                port = struct.unpack('!H', addr_data[4:6])[0]
                return host, port
                
            elif atyp == 3:  # 域名
                addr_len_data = client_socket.recv(1)
                if len(addr_len_data) != 1:
                    return None, None
                addr_len = addr_len_data[0]
                
                addr_data = client_socket.recv(addr_len + 2)
                if len(addr_data) != addr_len + 2:
                    return None, None
                
                host = addr_data[:addr_len].decode('utf-8')
                port = struct.unpack('!H', addr_data[addr_len:addr_len+2])[0]
                return host, port
                
            else:
                logger.error(f"不支持的地址类型: {atyp}")
                return None, None
                
        except Exception as e:
            logger.error(f"解析地址失败: {e}")
            return None, None

    def relay_data(self, client_socket: socket.socket, target_socket: socket.socket):
        """双向数据转发"""
        def forward_data(src: socket.socket, dst: socket.socket, direction: str):
            try:
                while True:
                    data = src.recv(4096)
                    if not data:
                        break
                    dst.send(data)
            except Exception:
                pass
            finally:
                src.close()
                dst.close()
        
        # 创建双向转发线程
        client_to_target = threading.Thread(
            target=forward_data, 
            args=(client_socket, target_socket, "client->target")
        )
        target_to_client = threading.Thread(
            target=forward_data, 
            args=(target_socket, client_socket, "target->client")
        )
        
        client_to_target.daemon = True
        target_to_client.daemon = True
        
        client_to_target.start()
        target_to_client.start()
        
        # 等待其中一个连接关闭
        client_to_target.join()
        target_to_client.join()

if __name__ == '__main__':
    print("=== 最简SOCKS5代理服务器 ===")
    print("启动中...")
    
    server = SOCKS5Server(host='0.0.0.0', port=1080)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n服务器停止")
        logger.info("服务器被用户停止")