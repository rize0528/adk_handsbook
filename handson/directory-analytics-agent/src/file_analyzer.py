"""
File Analyzer Module

提供文件分析和統計功能
"""

import os
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime
from collections import defaultdict, Counter
import hashlib

from .mcp_client import DirectoryInfo, FileInfo


class FileAnalyzer:
    """文件分析器"""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def analyze_directory(self, directory_path: str, 
                              directory_info: DirectoryInfo) -> Dict[str, Any]:
        """分析目錄並返回統計數據"""
        try:
            self.logger.info(f"開始分析目錄: {directory_path}")
            
            # 基本統計
            basic_stats = self._calculate_basic_stats(directory_info)
            
            # 文件類型分析
            file_type_stats = self._analyze_file_types(directory_info.files)
            
            # 大小分析
            size_stats = self._analyze_file_sizes(directory_info.files)
            
            # 時間分析
            time_stats = self._analyze_modification_times(directory_info.files)
            
            # 目錄深度分析
            depth_stats = self._analyze_directory_depth(directory_info)
            
            # 大文件識別
            large_files = self._identify_large_files(directory_info.files)
            
            # 重複文件檢測
            duplicate_stats = await self._detect_duplicates(directory_info.files)
            
            # 文件命名模式分析
            naming_patterns = self._analyze_naming_patterns(directory_info.files)
            
            return {
                "basic_stats": basic_stats,
                "file_types": file_type_stats,
                "size_analysis": size_stats,
                "time_analysis": time_stats,
                "depth_analysis": depth_stats,
                "large_files": large_files,
                "duplicates": duplicate_stats,
                "naming_patterns": naming_patterns,
                "analysis_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"目錄分析失敗: {e}")
            raise
    
    def _calculate_basic_stats(self, directory_info: DirectoryInfo) -> Dict[str, Any]:
        """計算基本統計數據"""
        return {
            "total_files": directory_info.total_files,
            "total_directories": directory_info.total_directories,
            "total_size": directory_info.total_size,
            "total_size_human": self._humanize_bytes(directory_info.total_size),
            "average_file_size": (
                directory_info.total_size / directory_info.total_files 
                if directory_info.total_files > 0 else 0
            ),
            "path": directory_info.path
        }
    
    def _analyze_file_types(self, files: List[FileInfo]) -> Dict[str, Any]:
        """分析文件類型分布"""
        # 按擴展名統計
        extension_counts = Counter()
        extension_sizes = defaultdict(int)
        
        # 按 MIME 類型統計
        mime_counts = Counter()
        mime_sizes = defaultdict(int)
        
        for file_info in files:
            ext = file_info.extension or 'no_extension'
            mime_type = file_info.type
            
            extension_counts[ext] += 1
            extension_sizes[ext] += file_info.size
            
            mime_counts[mime_type] += 1
            mime_sizes[mime_type] += file_info.size
        
        # 計算百分比
        total_files = len(files)
        total_size = sum(f.size for f in files)
        
        extension_stats = {}
        for ext in extension_counts:
            extension_stats[ext] = {
                "count": extension_counts[ext],
                "size": extension_sizes[ext],
                "count_percentage": (extension_counts[ext] / total_files * 100) if total_files > 0 else 0,
                "size_percentage": (extension_sizes[ext] / total_size * 100) if total_size > 0 else 0,
                "size_human": self._humanize_bytes(extension_sizes[ext])
            }
        
        mime_stats = {}
        for mime in mime_counts:
            mime_stats[mime] = {
                "count": mime_counts[mime],
                "size": mime_sizes[mime],
                "count_percentage": (mime_counts[mime] / total_files * 100) if total_files > 0 else 0,
                "size_percentage": (mime_sizes[mime] / total_size * 100) if total_size > 0 else 0,
                "size_human": self._humanize_bytes(mime_sizes[mime])
            }
        
        return {
            "by_extension": extension_stats,
            "by_mime_type": mime_stats,
            "unique_extensions": len(extension_counts),
            "unique_mime_types": len(mime_counts)
        }
    
    def _analyze_file_sizes(self, files: List[FileInfo]) -> Dict[str, Any]:
        """分析文件大小分布"""
        if not files:
            return {"message": "沒有文件進行大小分析"}
        
        sizes = [f.size for f in files]
        sizes.sort()
        
        # 計算統計值
        total_size = sum(sizes)
        count = len(sizes)
        min_size = min(sizes)
        max_size = max(sizes)
        median_size = sizes[count // 2]
        mean_size = total_size / count
        
        # 計算百分位數
        percentiles = {}
        for p in [25, 50, 75, 90, 95, 99]:
            idx = int(count * p / 100)
            percentiles[f"p{p}"] = sizes[min(idx, count - 1)]
        
        # 大小分級統計
        size_categories = {
            "tiny": 0,      # < 1KB
            "small": 0,     # 1KB - 1MB
            "medium": 0,    # 1MB - 10MB
            "large": 0,     # 10MB - 100MB
            "huge": 0       # > 100MB
        }
        
        for size in sizes:
            if size < 1024:
                size_categories["tiny"] += 1
            elif size < 1024 * 1024:
                size_categories["small"] += 1
            elif size < 10 * 1024 * 1024:
                size_categories["medium"] += 1
            elif size < 100 * 1024 * 1024:
                size_categories["large"] += 1
            else:
                size_categories["huge"] += 1
        
        return {
            "total_size": total_size,
            "total_size_human": self._humanize_bytes(total_size),
            "count": count,
            "min_size": min_size,
            "max_size": max_size,
            "mean_size": mean_size,
            "median_size": median_size,
            "min_size_human": self._humanize_bytes(min_size),
            "max_size_human": self._humanize_bytes(max_size),
            "mean_size_human": self._humanize_bytes(int(mean_size)),
            "median_size_human": self._humanize_bytes(median_size),
            "percentiles": {k: self._humanize_bytes(v) for k, v in percentiles.items()},
            "size_categories": size_categories
        }
    
    def _analyze_modification_times(self, files: List[FileInfo]) -> Dict[str, Any]:
        """分析文件修改時間"""
        if not files:
            return {"message": "沒有文件進行時間分析"}
        
        modification_times = [f.modified_time for f in files]
        modification_times.sort()
        
        oldest = modification_times[0]
        newest = modification_times[-1]
        
        # 按年份統計
        year_counts = Counter()
        for dt in modification_times:
            year_counts[dt.year] += 1
        
        # 按月份統計（最近一年）
        recent_year = datetime.now().year
        month_counts = Counter()
        for dt in modification_times:
            if dt.year == recent_year:
                month_counts[dt.month] += 1
        
        # 最近活動分析
        now = datetime.now()
        recent_activity = {
            "last_24h": 0,
            "last_week": 0,
            "last_month": 0,
            "last_year": 0
        }
        
        for dt in modification_times:
            delta = now - dt
            if delta.days == 0:
                recent_activity["last_24h"] += 1
            if delta.days <= 7:
                recent_activity["last_week"] += 1
            if delta.days <= 30:
                recent_activity["last_month"] += 1
            if delta.days <= 365:
                recent_activity["last_year"] += 1
        
        return {
            "oldest_file": oldest.isoformat(),
            "newest_file": newest.isoformat(),
            "time_span_days": (newest - oldest).days,
            "by_year": dict(year_counts),
            "by_month_current_year": dict(month_counts),
            "recent_activity": recent_activity
        }
    
    def _analyze_directory_depth(self, directory_info: DirectoryInfo) -> Dict[str, Any]:
        """分析目錄深度"""
        base_path = Path(directory_info.path)
        
        depths = []
        max_depth = 0
        depth_counts = Counter()
        
        for file_info in directory_info.files:
            file_path = Path(file_info.path)
            try:
                relative_path = file_path.relative_to(base_path)
                depth = len(relative_path.parts) - 1  # 減1因為文件本身不算深度
                depths.append(depth)
                max_depth = max(max_depth, depth)
                depth_counts[depth] += 1
            except ValueError:
                # 文件不在基路徑下
                continue
        
        avg_depth = sum(depths) / len(depths) if depths else 0
        
        return {
            "max_depth": max_depth,
            "average_depth": avg_depth,
            "depth_distribution": dict(depth_counts)
        }
    
    def _identify_large_files(self, files: List[FileInfo], 
                            threshold: int = 10 * 1024 * 1024) -> List[Dict[str, Any]]:
        """識別大文件（默認 > 10MB）"""
        large_files = [f for f in files if f.size > threshold]
        large_files.sort(key=lambda x: x.size, reverse=True)
        
        return [
            {
                "name": f.name,
                "path": f.path,
                "size": f.size,
                "size_human": self._humanize_bytes(f.size),
                "type": f.type,
                "extension": f.extension,
                "modified_time": f.modified_time.isoformat()
            }
            for f in large_files[:20]  # 最多返回20個最大的文件
        ]
    
    async def _detect_duplicates(self, files: List[FileInfo]) -> Dict[str, Any]:
        """檢測重複文件（基於大小和部分內容hash）"""
        # 首先按大小分組
        size_groups = defaultdict(list)
        for file_info in files:
            if file_info.size > 0:  # 忽略空文件
                size_groups[file_info.size].append(file_info)
        
        # 找出有多個文件的大小組
        potential_duplicates = {size: file_list for size, file_list in size_groups.items() 
                               if len(file_list) > 1}
        
        duplicates = []
        total_duplicate_size = 0
        
        # 對於每個潛在重複組，計算文件hash進行精確比較
        for size, file_list in potential_duplicates.items():
            hash_groups = defaultdict(list)
            
            for file_info in file_list:
                try:
                    file_hash = await self._calculate_file_hash(file_info.path)
                    hash_groups[file_hash].append(file_info)
                except Exception as e:
                    self.logger.warning(f"無法計算文件hash: {file_info.path} - {e}")
                    continue
            
            # 找出真正的重複文件
            for file_hash, duplicate_files in hash_groups.items():
                if len(duplicate_files) > 1:
                    duplicate_group = {
                        "hash": file_hash,
                        "size": size,
                        "size_human": self._humanize_bytes(size),
                        "count": len(duplicate_files),
                        "files": [
                            {
                                "name": f.name,
                                "path": f.path,
                                "modified_time": f.modified_time.isoformat()
                            }
                            for f in duplicate_files
                        ]
                    }
                    duplicates.append(duplicate_group)
                    total_duplicate_size += size * (len(duplicate_files) - 1)  # 重複佔用的空間
        
        return {
            "duplicate_groups": duplicates,
            "total_duplicate_groups": len(duplicates),
            "total_duplicate_files": sum(group["count"] - 1 for group in duplicates),
            "wasted_space": total_duplicate_size,
            "wasted_space_human": self._humanize_bytes(total_duplicate_size)
        }
    
    async def _calculate_file_hash(self, file_path: str, chunk_size: int = 8192) -> str:
        """計算文件hash（MD5）"""
        hash_md5 = hashlib.md5()
        
        def read_file():
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(chunk_size), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        
        # 在執行器中運行以避免阻塞
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, read_file)
    
    def _analyze_naming_patterns(self, files: List[FileInfo]) -> Dict[str, Any]:
        """分析文件命名模式"""
        names = [f.name for f in files]
        
        # 常見前綴
        prefixes = Counter()
        # 常見後綴（除了擴展名）
        suffixes = Counter()
        # 包含數字的文件
        numeric_files = 0
        # 包含日期模式的文件
        date_pattern_files = 0
        # 包含空格的文件
        space_files = 0
        # 全大寫/全小寫文件
        uppercase_files = 0
        lowercase_files = 0
        
        import re
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
            r'\d{8}',              # YYYYMMDD
            r'\d{6}',              # YYMMDD
        ]
        
        for name in names:
            name_without_ext = Path(name).stem
            
            # 前綴分析（前3個字符）
            if len(name_without_ext) >= 3:
                prefixes[name_without_ext[:3]] += 1
            
            # 後綴分析（最後3個字符，除了擴展名）
            if len(name_without_ext) >= 3:
                suffixes[name_without_ext[-3:]] += 1
            
            # 數字檢測
            if re.search(r'\d', name):
                numeric_files += 1
            
            # 日期模式檢測
            for pattern in date_patterns:
                if re.search(pattern, name):
                    date_pattern_files += 1
                    break
            
            # 空格檢測
            if ' ' in name:
                space_files += 1
            
            # 大小寫檢測
            if name_without_ext.isupper():
                uppercase_files += 1
            elif name_without_ext.islower():
                lowercase_files += 1
        
        # 只保留出現頻率較高的模式
        common_prefixes = {k: v for k, v in prefixes.items() if v > 1}
        common_suffixes = {k: v for k, v in suffixes.items() if v > 1}
        
        total_files = len(files)
        
        return {
            "common_prefixes": common_prefixes,
            "common_suffixes": common_suffixes,
            "files_with_numbers": numeric_files,
            "files_with_numbers_percent": (numeric_files / total_files * 100) if total_files > 0 else 0,
            "files_with_date_patterns": date_pattern_files,
            "files_with_date_patterns_percent": (date_pattern_files / total_files * 100) if total_files > 0 else 0,
            "files_with_spaces": space_files,
            "files_with_spaces_percent": (space_files / total_files * 100) if total_files > 0 else 0,
            "uppercase_files": uppercase_files,
            "lowercase_files": lowercase_files,
            "mixed_case_files": total_files - uppercase_files - lowercase_files
        }
    
    def _humanize_bytes(self, bytes_value: int) -> str:
        """將字節數轉換為人類可讀格式"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"


# 測試函數
async def test_file_analyzer():
    """測試文件分析器"""
    from .mcp_client import MCPFileSystemClient
    
    # 創建測試配置
    config = {"filesystem_server": {"command": "echo", "args": []}}
    
    async with MCPFileSystemClient(config) as mcp_client:
        analyzer = FileAnalyzer()
        
        # 獲取當前目錄信息
        current_dir = "."
        directory_info = await mcp_client.list_directory(current_dir)
        
        print(f"分析目錄: {directory_info.path}")
        print(f"文件數量: {directory_info.total_files}")
        
        # 執行分析
        analysis_result = await analyzer.analyze_directory(current_dir, directory_info)
        
        print("\n=== 基本統計 ===")
        basic = analysis_result["basic_stats"]
        print(f"總文件數: {basic['total_files']}")
        print(f"總大小: {basic['total_size_human']}")
        print(f"平均文件大小: {analyzer._humanize_bytes(int(basic['average_file_size']))}")
        
        print("\n=== 文件類型分布 ===")
        file_types = analysis_result["file_types"]["by_extension"]
        for ext, stats in sorted(file_types.items(), key=lambda x: x[1]["count"], reverse=True)[:10]:
            print(f"{ext}: {stats['count']} 個文件 ({stats['size_human']})")
        
        print("\n=== 大文件 ===")
        large_files = analysis_result["large_files"]
        for file_info in large_files[:5]:
            print(f"{file_info['name']}: {file_info['size_human']}")
        
        print("\n=== 重複文件 ===")
        duplicates = analysis_result["duplicates"]
        print(f"重複文件組: {duplicates['total_duplicate_groups']}")
        print(f"浪費空間: {duplicates['wasted_space_human']}")


if __name__ == "__main__":
    asyncio.run(test_file_analyzer())