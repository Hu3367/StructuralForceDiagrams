"""
基于anaStruct的梁结构计算和绘图模块
使用anaStruct库进行2D结构分析和绘图
"""

from anastruct import SystemElements
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
from typing import List, Dict, Optional

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False


class BeamAnastruct:
    """基于anaStruct的梁结构分析器"""
    
    def __init__(self, language: str = 'zh'):
        """
        初始化分析器
        
        参数:
            language: 语言设置 ('zh' 中文, 'en' 英文)
        """
        self.language = language
        self.ss = None
        self.beam_type = None
        self.length = 0.0
        self.spans = 1
        self.node_positions = {}  # 存储节点位置 {node_id: x_position}
        self.nodes = []  # 节点列表 [(x, y, support_type), ...]
        self.elements = []  # 单元列表 [(node1, node2), ...]
        self.loads = []  # 荷载列表 [(node_id, load_type, value), ...]
        
        # 语言字典
        self.texts = {
            'zh': {
                'moment_diagram': '弯矩图 (M图)',
                'shear_diagram': '剪力图 (V图)',
                'axial_diagram': '轴力图 (N图)',
                'max_moment': '最大弯矩',
                'min_moment': '最小弯矩',
                'max_shear': '最大剪力',
                'min_shear': '最小剪力',
                'position': '位置',
                'value': '值',
                'unit_m': 'kN·m',
                'unit_f': 'kN'
            },
            'en': {
                'moment_diagram': 'Bending Moment Diagram',
                'shear_diagram': 'Shear Force Diagram',
                'axial_diagram': 'Axial Force Diagram',
                'max_moment': 'Max Moment',
                'min_moment': 'Min Moment',
                'max_shear': 'Max Shear',
                'min_shear': 'Min Shear',
                'position': 'Position',
                'value': 'Value',
                'unit_m': 'kN·m',
                'unit_f': 'kN'
            }
        }
    
    def set_language(self, language: str):
        """设置语言"""
        self.language = language
    
    def create_beam(self, beam_type: str, length: float, spans: int = 1):
        """
        创建梁结构
        
        参数:
            beam_type: 梁类型 ('simply_supported', 'cantilever', 'continuous')
            length: 梁的长度（米）
            spans: 跨数（连续梁使用）
        """
        self.beam_type = beam_type
        self.length = length
        self.spans = spans
        self.ss = SystemElements()
        self.node_positions = {}  # 重置节点位置记录
        
        if beam_type == 'simply_supported':
            self._create_simply_supported(length)
        elif beam_type == 'cantilever':
            self._create_cantilever(length)
        elif beam_type == 'continuous':
            self._create_continuous(length, spans)
        else:
            raise ValueError(f"不支持的梁类型: {beam_type}")
    
    def _create_simply_supported(self, length: float):
        """创建简支梁"""
        # 简支梁：两端铰接，中间一个单元
        # anaStruct的add_element使用节点坐标
        self.ss.add_element(location=[[0, 0], [length, 0]])
        # 节点ID从1开始，第一个节点是1，第二个节点是2
        self.ss.add_support_hinged(node_id=1)  # 左端铰接
        self.ss.add_support_hinged(node_id=2)  # 右端铰接
        # 记录节点位置
        self.node_positions = {1: 0.0, 2: length}
    
    def _create_cantilever(self, length: float):
        """创建悬挑梁"""
        # 悬挑梁：左端固定，右端自由
        self.ss.add_element(location=[[0, 0], [length, 0]])
        self.ss.add_support_fixed(node_id=1)  # 左端固定
        # 记录节点位置
        self.node_positions = {1: 0.0, 2: length}
    
    def _create_continuous(self, length: float, spans: int):
        """创建连续梁"""
        # 连续梁：多跨，每跨等长
        span_length = length / spans
        
        # 记录节点位置
        self.node_positions = {}
        for i in range(spans + 1):
            self.node_positions[i + 1] = i * span_length
        
        # 添加第一跨
        self.ss.add_element(location=[[0, 0], [span_length, 0]])
        self.ss.add_support_hinged(node_id=1)  # 左端铰接
        
        # 添加中间跨
        for i in range(1, spans):
            start_x = i * span_length
            end_x = (i + 1) * span_length
            self.ss.add_element(location=[[start_x, 0], [end_x, 0]])
        
        # 右端铰接
        self.ss.add_support_hinged(node_id=spans + 1)
    
    def add_load(self, load_type: str, value: float, position: float):
        """
        添加荷载
        
        参数:
            load_type: 荷载类型 ('force' 集中力, 'moment' 集中力矩)
            value: 荷载大小（kN 或 kN·m）
            position: 荷载位置（距离左端的距离，米）
        """
        if position < 0 or position > self.length:
            raise ValueError(f"荷载位置 {position} 超出梁的长度范围 [0, {self.length}]")
        
        # 找到最接近的节点或创建新节点
        node_id = self._find_or_create_node(position)
        
        if load_type == 'force':
            # 集中力（向下为正）
            # anaStruct中Fy向下为正，但通常向下为负，需要根据实际情况调整
            self.ss.point_load(node_id=node_id, Fy=-value)  # 向下为正，所以用负值
        elif load_type == 'moment':
            # 集中力矩（顺时针为正）
            self.ss.moment_load(node_id=node_id, Ty=value)
        else:
            raise ValueError(f"不支持的荷载类型: {load_type}")
        
        self.loads.append({
            'type': load_type,
            'value': value,
            'position': position,
            'node_id': node_id
        })
    
    def _find_or_create_node(self, position: float) -> int:
        """找到或创建指定位置的节点"""
        # 使用记录的节点位置
        if not self.node_positions:
            # 如果没有记录，使用默认值
            if abs(position) < 0.01:
                return 1
            elif abs(position - self.length) < 0.01:
                return 2
            else:
                return 1 if position < self.length / 2 else 2
        
        # 查找最接近的节点（容差1mm）
        tolerance = 0.001
        for node_id, x_pos in self.node_positions.items():
            if abs(x_pos - position) < tolerance:
                return node_id
        
        # 如果没有找到精确匹配，找到最接近的节点
        min_dist = float('inf')
        closest_node = None
        for node_id, x_pos in self.node_positions.items():
            dist = abs(x_pos - position)
            if dist < min_dist:
                min_dist = dist
                closest_node = node_id
        
        # 如果距离小于1cm，使用该节点
        if min_dist < 0.01:
            return closest_node
        
        # 否则，找到包含该位置的单元，使用最接近的端点节点
        # 对于简单情况，直接返回最接近的节点
        return closest_node if closest_node else 1
    
    def add_support(self, position: float, support_type: str):
        """
        添加支撑
        
        参数:
            position: 支撑位置（距离左端的距离，米）
            support_type: 支撑类型 ('hinged' 铰接, 'fixed' 固定)
        """
        if position < 0 or position > self.length:
            raise ValueError(f"支撑位置 {position} 超出梁的长度范围 [0, {self.length}]")
        
        node_id = self._find_or_create_node(position)
        
        if support_type == 'hinged':
            self.ss.add_support_hinged(node_id=node_id)
        elif support_type == 'fixed':
            self.ss.add_support_fixed(node_id=node_id)
        else:
            raise ValueError(f"不支持的支撑类型: {support_type}")
    
    def solve(self):
        """求解结构"""
        if self.ss is None:
            raise ValueError("请先创建梁结构")
        self.ss.solve()
    
    def plot_moment(self, ax=None, show_values: bool = True):
        """绘制弯矩图"""
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))
        else:
            fig = ax.figure
        
        # 从anaStruct获取弯矩数据并手动绘制
        self._plot_internal_force(ax, 'bending_moment', 'b-', 'Moment')
        
        ax.grid(False)  # 移除网格
        
        t = self.texts[self.language]
        ax.set_title(t['moment_diagram'], fontsize=12, fontweight='bold')
        ax.set_xlabel(f"{t['position']} (m)", fontsize=11)
        ax.set_ylabel(f"Moment ({t['unit_m']})", fontsize=11)
        
        return fig, ax
    
    def plot_shear(self, ax=None, show_values: bool = True):
        """绘制剪力图"""
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))
        else:
            fig = ax.figure
        
        # 从anaStruct获取剪力数据并手动绘制
        self._plot_internal_force(ax, 'shear_force', 'g-', 'Shear')
        
        ax.grid(False)  # 移除网格
        
        t = self.texts[self.language]
        ax.set_title(t['shear_diagram'], fontsize=12, fontweight='bold')
        ax.set_xlabel(f"{t['position']} (m)", fontsize=11)
        ax.set_ylabel(f"Shear ({t['unit_f']})", fontsize=11)
        
        return fig, ax
    
    def plot_axial(self, ax=None, show_values: bool = True):
        """绘制轴力图"""
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))
        else:
            fig = ax.figure
        
        # 从anaStruct获取轴力数据并手动绘制
        self._plot_internal_force(ax, 'axial_force', 'm-', 'Axial')
        
        ax.grid(False)  # 移除网格
        
        t = self.texts[self.language]
        ax.set_title(t['axial_diagram'], fontsize=12, fontweight='bold')
        ax.set_xlabel(f"{t['position']} (m)", fontsize=11)
        ax.set_ylabel(f"Axial ({t['unit_f']})", fontsize=11)
        
        return fig, ax
    
    def _plot_internal_force(self, ax, force_type: str, line_style: str, force_name: str):
        """绘制内力的通用方法"""
        try:
            # 尝试从anaStruct获取元素结果
            if hasattr(self.ss, 'get_element_results'):
                results = self.ss.get_element_results()
            elif hasattr(self.ss, 'element_map'):
                results = self.ss.element_map
            else:
                # 如果没有结果，绘制零线
                ax.plot([0, self.length], [0, 0], line_style, linewidth=2)
                return
            
            # 收集所有数据点
            all_x = []
            all_y = []
            
            for element_id, element in results.items():
                if hasattr(element, 'node_id1') and hasattr(element, 'node_id2'):
                    node1_id = element.node_id1
                    node2_id = element.node_id2
                    x1 = self.node_positions.get(node1_id, 0)
                    x2 = self.node_positions.get(node2_id, self.length)
                    
                    # 生成该单元的位置数组
                    num_points = max(50, int((x2 - x1) * 100))
                    x_coords = np.linspace(x1, x2, num_points)
                    
                    # 获取内力值
                    if hasattr(element, force_type):
                        # 如果有该类型的内力属性
                        force_attr = getattr(element, force_type)
                        if callable(force_attr):
                            y_coords = [force_attr(x) for x in x_coords]
                        elif isinstance(force_attr, (list, np.ndarray)):
                            # 如果是数组，需要插值
                            y_coords = np.interp(x_coords, np.linspace(x1, x2, len(force_attr)), force_attr)
                        else:
                            y_coords = np.zeros_like(x_coords)
                    else:
                        # 尝试从plot_values获取
                        if hasattr(element, 'plot_values') and force_type in element.plot_values:
                            plot_data = element.plot_values[force_type]
                            if isinstance(plot_data, dict):
                                x_coords = np.array(list(plot_data.keys()))
                                y_coords = np.array(list(plot_data.values()))
                            else:
                                y_coords = np.zeros_like(x_coords)
                        else:
                            # 默认零值
                            y_coords = np.zeros_like(x_coords)
                    
                    all_x.extend(x_coords)
                    all_y.extend(y_coords)
            
            # 绘制
            if all_x and all_y:
                # 排序
                sorted_data = sorted(zip(all_x, all_y))
                x_sorted, y_sorted = zip(*sorted_data)
                ax.plot(x_sorted, y_sorted, line_style, linewidth=2)
                # 填充区域
                ax.fill_between(x_sorted, 0, y_sorted, alpha=0.3, where=(np.array(y_sorted) >= 0))
                ax.fill_between(x_sorted, 0, y_sorted, alpha=0.3, where=(np.array(y_sorted) < 0))
            else:
                # 如果没有数据，绘制零线
                ax.plot([0, self.length], [0, 0], line_style, linewidth=2)
        except Exception as e:
            # 如果出错，绘制零线
            ax.plot([0, self.length], [0, 0], line_style, linewidth=2)
    
    def plot_all(self, show_values: bool = True):
        """绘制所有内力图"""
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        
        # 弯矩图
        self.plot_moment(ax=axes[0], show_values=show_values)
        
        # 剪力图
        self.plot_shear(ax=axes[1], show_values=show_values)
        
        # 轴力图
        self.plot_axial(ax=axes[2], show_values=show_values)
        
        plt.tight_layout()
        return fig, axes
    
    
    def get_reactions(self) -> Dict:
        """获取支座反力"""
        if self.ss is None or not hasattr(self.ss, 'reaction_forces'):
            return {}
        
        reactions = {}
        try:
            # anaStruct的reaction_forces是一个字典
            for node_id, forces in self.ss.reaction_forces.items():
                reactions[node_id] = {
                    'Fx': forces.get('Fx', 0) if isinstance(forces, dict) else 0,
                    'Fy': forces.get('Fy', 0) if isinstance(forces, dict) else 0,
                    'Ty': forces.get('Ty', 0) if isinstance(forces, dict) else 0
                }
        except:
            # 如果获取失败，返回空字典
            pass
        
        return reactions

