"""
MCP (Model Context Protocol) Client for File System Operations

使用 MCP 協議與文件系統交互的客戶端
"""

import asyncio
import json
import logging
import os
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime

import aiohttp


@dataclass
class FileInfo:
    """文件信息數據類"""
    name: str
    path: str
    size: int
    type: str
    extension: str
    modified_time: datetime
    is_directory: bool
    permissions: str


@dataclass
class DirectoryInfo:
    """目錄信息數據類"""
    path: str
    total_files: int
    total_directories: int
    total_size: int
    files: List[FileInfo]
    subdirectories: List[str]


class MCPFileSystemClient:
    """MCP 文件系統客戶端"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.server_process = None
        self.session = None
        self.base_url = "http://localhost:3000"  # MCP 服務器默認端口
        
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def __aenter__(self):
        """異步上下文管理器入口"""
        await self.start_server()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """異步上下文管理器出口"""
        await self.stop_server()
    
    async def start_server(self):
        """啟動 MCP 文件系統服務器"""
        try:
            # 檢查是否已有服務器運行
            if await self._check_server_running():
                self.logger.info("MCP 服務器已經在運行")
                return
            
            # 啟動新的服務器進程
            server_config = self.config.get("filesystem_server", {})
            command = server_config.get("command", "mcp-server-filesystem")
            args = server_config.get("args", ["--port", "3000"])
            env = {**os.environ, **server_config.get("env", {})}
            
            self.server_process = subprocess.Popen(
                [command] + args,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # 等待服務器啟動
            await asyncio.sleep(2)
            
            if await self._check_server_running():
                self.logger.info("MCP 文件系統服務器啟動成功")
            else:
                raise Exception("MCP 服務器啟動失敗")
                
        except Exception as e:
            self.logger.error(f"啟動 MCP 服務器失敗: {e}")
            # 回退到直接文件系統操作
            self.logger.warning("回退到直接文件系統操作模式")
    
    async def stop_server(self):
        """停止 MCP 服務器"""
        if self.server_process:
            self.server_process.terminate()
            try:
                await asyncio.wait_for(
                    asyncio.create_task(self._wait_for_process()), 
                    timeout=5.0
                )
            except asyncio.TimeoutError:
                self.server_process.kill()
            
            self.server_process = None
            self.logger.info("MCP 服務器已停止")
        
        if self.session:
            await self.session.close()
    
    async def _wait_for_process(self):
        """等待進程結束"""
        while self.server_process.poll() is None:
            await asyncio.sleep(0.1)
    
    async def _check_server_running(self) -> bool:
        """檢查服務器是否運行"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/health") as response:
                    return response.status == 200
        except:
            return False
    
    async def _make_request(self, endpoint: str, method: str = "GET", 
                          data: Optional[Dict] = None) -> Dict[str, Any]:
        """發送 MCP 請求"""
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            url = f"{self.base_url}{endpoint}"
            
            if method == "GET":
                async with self.session.get(url) as response:
                    return await response.json()
            elif method == "POST":
                async with self.session.post(url, json=data) as response:
                    return await response.json()
                    
        except Exception as e:
            self.logger.warning(f"MCP 請求失敗，回退到本地操作: {e}")
            # 回退到直接文件系統操作
            return await self._fallback_operation(endpoint, method, data)
    
    async def _fallback_operation(self, endpoint: str, method: str, 
                                data: Optional[Dict]) -> Dict[str, Any]:
        """回退到本地文件系統操作"""
        if "/list" in endpoint:
            path = data.get("path") if data else "."
            return await self._list_directory_local(path)
        elif "/info" in endpoint:
            path = data.get("path") if data else "."
            return await self._get_file_info_local(path)
        else:
            raise Exception(f"不支持的回退操作: {endpoint}")
    
    async def list_directory(self, directory_path: str, 
                           recursive: bool = False) -> DirectoryInfo:
        """列出目錄內容"""
        try:
            # 嘗試通過 MCP 服務器
            response = await self._make_request(
                "/filesystem/list",
                "POST",
                {
                    "path": directory_path,
                    "recursive": recursive
                }
            )
            
            if "error" in response:
                raise Exception(response["error"])
            
            return self._parse_directory_response(response)
            
        except Exception as e:
            self.logger.warning(f"MCP 目錄列表失敗，使用本地操作: {e}")
            return await self._list_directory_local(directory_path, recursive)
    
    async def _list_directory_local(self, directory_path: str, 
                                  recursive: bool = False) -> DirectoryInfo:
        """本地目錄列表操作"""
        path = Path(directory_path)
        
        if not path.exists():
            raise FileNotFoundError(f"目錄不存在: {directory_path}")
        
        if not path.is_dir():
            raise NotADirectoryError(f"路徑不是目錄: {directory_path}")
        
        files = []
        subdirectories = []
        total_size = 0
        
        def scan_directory(current_path: Path, current_recursive: bool = False):
            nonlocal total_size
            
            try:
                for item in current_path.iterdir():
                    try:
                        stat = item.stat()
                        
                        if item.is_file():
                            file_info = FileInfo(
                                name=item.name,
                                path=str(item),
                                size=stat.st_size,
                                type=self._get_file_type(item),
                                extension=item.suffix.lower(),
                                modified_time=datetime.fromtimestamp(stat.st_mtime),
                                is_directory=False,
                                permissions=oct(stat.st_mode)[-3:]
                            )
                            files.append(file_info)
                            total_size += stat.st_size
                            
                        elif item.is_dir():
                            subdirectories.append(str(item))
                            
                            if current_recursive:
                                scan_directory(item, True)
                                
                    except (PermissionError, OSError) as e:
                        self.logger.warning(f"無法訪問: {item} - {e}")
                        continue
                        
            except (PermissionError, OSError) as e:
                self.logger.error(f"無法掃描目錄: {current_path} - {e}")
        
        # 執行掃描
        scan_directory(path, recursive)
        
        return DirectoryInfo(
            path=directory_path,
            total_files=len(files),
            total_directories=len(subdirectories),
            total_size=total_size,
            files=files,
            subdirectories=subdirectories
        )
    
    def _get_file_type(self, file_path: Path) -> str:
        """獲取文件類型"""
        try:
            import magic
            return magic.from_file(str(file_path), mime=True)
        except ImportError:
            # 回退到基於擴展名的檢測
            extension = file_path.suffix.lower()
            type_mapping = {
                '.txt': 'text/plain',
                '.py': 'text/x-python',
                '.js': 'text/javascript',
                '.html': 'text/html',
                '.css': 'text/css',
                '.json': 'application/json',
                '.xml': 'application/xml',
                '.pdf': 'application/pdf',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.mp4': 'video/mp4',
                '.mp3': 'audio/mpeg',
                '.zip': 'application/zip',
                '.tar': 'application/x-tar',
                '.gz': 'application/gzip'
            }
            return type_mapping.get(extension, 'application/octet-stream')
    
    async def get_file_info(self, file_path: str) -> FileInfo:
        """獲取文件信息"""
        try:
            response = await self._make_request(
                "/filesystem/info",
                "POST",
                {"path": file_path}
            )
            
            if "error" in response:
                raise Exception(response["error"])
            
            return self._parse_file_info_response(response)
            
        except Exception as e:
            self.logger.warning(f"MCP 文件信息獲取失敗，使用本地操作: {e}")
            return await self._get_file_info_local(file_path)
    
    async def _get_file_info_local(self, file_path: str) -> FileInfo:
        """本地文件信息獲取"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        stat = path.stat()
        
        return FileInfo(
            name=path.name,
            path=str(path),
            size=stat.st_size,
            type=self._get_file_type(path),
            extension=path.suffix.lower(),
            modified_time=datetime.fromtimestamp(stat.st_mtime),
            is_directory=path.is_dir(),
            permissions=oct(stat.st_mode)[-3:]
        )
    
    def _parse_directory_response(self, response: Dict[str, Any]) -> DirectoryInfo:
        """解析目錄響應"""
        # 這裡需要根據實際 MCP 服務器的響應格式進行調整
        data = response.get("data", {})
        
        files = []
        for file_data in data.get("files", []):
            files.append(FileInfo(**file_data))
        
        return DirectoryInfo(
            path=data.get("path"),
            total_files=data.get("total_files", 0),
            total_directories=data.get("total_directories", 0),
            total_size=data.get("total_size", 0),
            files=files,
            subdirectories=data.get("subdirectories", [])
        )
    
    def _parse_file_info_response(self, response: Dict[str, Any]) -> FileInfo:
        """解析文件信息響應"""
        data = response.get("data", {})
        return FileInfo(**data)
    
    async def calculate_directory_size(self, directory_path: str) -> int:
        """計算目錄大小"""
        directory_info = await self.list_directory(directory_path, recursive=True)
        return directory_info.total_size
    
    async def find_large_files(self, directory_path: str, 
                             min_size: int = 10*1024*1024) -> List[FileInfo]:
        """查找大文件（默認 > 10MB）"""
        directory_info = await self.list_directory(directory_path, recursive=True)
        return [f for f in directory_info.files if f.size > min_size]
    
    async def get_file_type_distribution(self, directory_path: str) -> Dict[str, int]:
        """獲取文件類型分布"""
        directory_info = await self.list_directory(directory_path, recursive=True)
        
        distribution = {}
        for file_info in directory_info.files:
            ext = file_info.extension or 'no_extension'
            distribution[ext] = distribution.get(ext, 0) + 1
        
        return distribution
    
    async def health_check(self) -> bool:
        """健康檢查"""
        try:
            response = await self._make_request("/health")
            return response.get("status") == "ok"
        except:
            # 檢查本地文件系統操作是否正常
            try:
                await self._list_directory_local(".")
                return True
            except:
                return False


# 測試函數
async def test_mcp_client():
    """測試 MCP 客戶端"""
    config = {
        "filesystem_server": {
            "command": "python",
            "args": ["-m", "http.server", "3000"],  # 簡單的測試服務器
            "env": {}
        }
    }
    
    async with MCPFileSystemClient(config) as client:
        # 健康檢查
        print("執行健康檢查...")
        is_healthy = await client.health_check()
        print(f"MCP 客戶端狀態: {'正常' if is_healthy else '異常'}")
        
        # 測試目錄列表
        print("\n測試目錄列表...")
        current_dir = "."
        directory_info = await client.list_directory(current_dir)
        
        print(f"目錄: {directory_info.path}")
        print(f"文件數量: {directory_info.total_files}")
        print(f"子目錄數量: {directory_info.total_directories}")
        print(f"總大小: {directory_info.total_size} bytes")
        
        # 顯示前幾個文件
        print("\n前5個文件:")
        for file_info in directory_info.files[:5]:
            print(f"  {file_info.name} ({file_info.size} bytes)")
        
        # 測試文件類型分布
        print("\n文件類型分布:")
        distribution = await client.get_file_type_distribution(current_dir)
        for ext, count in sorted(distribution.items()):
            print(f"  {ext}: {count}")


if __name__ == "__main__":
    asyncio.run(test_mcp_client())