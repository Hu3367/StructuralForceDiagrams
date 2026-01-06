"""
梁结构计算模块
用于计算各种梁结构的内力（弯矩、剪力、轴力）
"""

import numpy as np
from typing import List, Tuple, Dict


class BeamCalculator:
    """梁结构计算器"""
    
    def __init__(self, beam_type: str, length: float, spans: int = 1):
        """
        初始化梁计算器
        
        参数:
            beam_type: 梁类型 ('simply_supported', 'cantilever', 'continuous')
            length: 梁的总长度（米）
            spans: 跨数（仅连续梁使用，默认为1）
        """
        self.beam_type = beam_type
        self.length = length
        self.spans = spans
        self.loads = []  # 存储荷载信息 [(type, value, position), ...]
        self.supports = []  # 存储支撑信息 [(position, type), ...]
        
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
        
        self.loads.append({
            'type': load_type,
            'value': value,
            'position': position
        })
    
    def add_support(self, position: float, support_type: str):
        """
        添加支撑
        
        参数:
            position: 支撑位置（距离左端的距离，米）
            support_type: 支撑类型 ('hinged' 铰接, 'fixed' 刚接/固定)
        """
        if position < 0 or position > self.length:
            raise ValueError(f"支撑位置 {position} 超出梁的长度范围 [0, {self.length}]")
        
        self.supports.append({
            'position': position,
            'type': support_type
        })
    
    def calculate_reactions(self) -> Dict:
        """
        计算支座反力
        
        返回:
            包含各支座反力的字典
        """
        if self.beam_type == 'simply_supported':
            return self._calculate_simply_supported_reactions()
        elif self.beam_type == 'cantilever':
            return self._calculate_cantilever_reactions()
        elif self.beam_type == 'continuous':
            return self._calculate_continuous_reactions()
        else:
            raise ValueError(f"不支持的梁类型: {self.beam_type}")
    
    def _calculate_simply_supported_reactions(self) -> Dict:
        """计算简支梁的支座反力"""
        # 简支梁通常有两个铰接支座，位于两端
        supports = sorted(self.supports, key=lambda x: x['position'])
        if len(supports) < 2:
            # 默认两端铰接
            left_support = 0
            right_support = self.length
        else:
            left_support = supports[0]['position']
            right_support = supports[-1]['position']
        
        # 计算所有荷载对右端点的力矩
        sum_moments = 0
        sum_forces = 0
        
        for load in self.loads:
            if load['type'] == 'force':
                # 集中力对右端点的力矩
                sum_moments += load['value'] * (right_support - load['position'])
                sum_forces += load['value']
            elif load['type'] == 'moment':
                # 集中力矩直接累加
                sum_moments += load['value']
        
        # 计算左端反力
        if right_support - left_support > 0:
            left_reaction = sum_moments / (right_support - left_support)
        else:
            left_reaction = 0
        
        # 计算右端反力
        right_reaction = sum_forces - left_reaction
        
        return {
            'left': {'force': left_reaction, 'position': left_support},
            'right': {'force': right_reaction, 'position': right_support}
        }
    
    def _calculate_cantilever_reactions(self) -> Dict:
        """计算悬挑梁的支座反力"""
        # 悬挑梁通常左端固定
        supports = sorted(self.supports, key=lambda x: x['position'])
        if len(supports) == 0:
            fixed_position = 0
        else:
            fixed_position = supports[0]['position']
        
        # 计算所有荷载
        sum_forces = 0
        sum_moments = 0
        
        for load in self.loads:
            if load['type'] == 'force':
                # 集中力
                sum_forces += load['value']
                # 对固定端的力矩
                sum_moments += load['value'] * (load['position'] - fixed_position)
            elif load['type'] == 'moment':
                # 集中力矩
                sum_moments += load['value']
        
        return {
            'fixed': {
                'force': -sum_forces,  # 反力与荷载方向相反
                'moment': -sum_moments,  # 反力矩与荷载方向相反
                'position': fixed_position
            }
        }
    
    def _calculate_continuous_reactions(self) -> Dict:
        """计算连续梁的支座反力（简化版本）"""
        # 对于连续梁，使用简化的方法
        # 这里使用三弯矩方程或矩阵位移法
        # 为简化，先使用类似简支梁的方法
        return self._calculate_simply_supported_reactions()
    
    def calculate_internal_forces(self, x: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        计算指定位置的内力
        
        参数:
            x: 位置数组（米）
        
        返回:
            (弯矩数组, 剪力数组, 轴力数组)
        """
        reactions = self.calculate_reactions()
        
        # 初始化内力数组
        M = np.zeros_like(x)  # 弯矩
        V = np.zeros_like(x)  # 剪力
        N = np.zeros_like(x)  # 轴力（对于梁，通常为0）
        
        if self.beam_type == 'simply_supported':
            M, V = self._calculate_simply_supported_internal_forces(x, reactions)
        elif self.beam_type == 'cantilever':
            M, V = self._calculate_cantilever_internal_forces(x, reactions)
        elif self.beam_type == 'continuous':
            M, V = self._calculate_continuous_internal_forces(x, reactions)
        
        return M, V, N
    
    def _calculate_simply_supported_internal_forces(self, x: np.ndarray, reactions: Dict) -> Tuple[np.ndarray, np.ndarray]:
        """计算简支梁的内力"""
        M = np.zeros_like(x)
        V = np.zeros_like(x)
        
        left_pos = reactions['left']['position']
        left_force = reactions['left']['force']
        right_pos = reactions['right']['position']
        right_force = reactions['right']['force']
        
        for i, xi in enumerate(x):
            # 计算剪力
            V[i] = left_force  # 从左边开始
            
            # 减去左端到当前位置之间的所有向下荷载
            for load in self.loads:
                if load['type'] == 'force' and load['position'] <= xi:
                    V[i] -= load['value']
            
            # 计算弯矩
            # 左端反力产生的弯矩
            M[i] = left_force * (xi - left_pos)
            
            # 减去荷载产生的弯矩
            for load in self.loads:
                if load['type'] == 'force' and load['position'] <= xi:
                    M[i] -= load['value'] * (xi - load['position'])
                elif load['type'] == 'moment' and load['position'] <= xi:
                    M[i] -= load['value']
        
        return M, V
    
    def _calculate_cantilever_internal_forces(self, x: np.ndarray, reactions: Dict) -> Tuple[np.ndarray, np.ndarray]:
        """计算悬挑梁的内力"""
        M = np.zeros_like(x)
        V = np.zeros_like(x)
        
        fixed_pos = reactions['fixed']['position']
        fixed_force = reactions['fixed']['force']
        fixed_moment = reactions['fixed']['moment']
        
        for i, xi in enumerate(x):
            if xi < fixed_pos:
                # 固定端左侧，内力为0
                M[i] = 0
                V[i] = 0
            else:
                # 计算剪力（从固定端开始）
                V[i] = fixed_force
                
                # 加上固定端到当前位置之间的所有荷载
                for load in self.loads:
                    if load['type'] == 'force' and fixed_pos <= load['position'] <= xi:
                        V[i] += load['value']
                
                # 计算弯矩
                # 固定端反力和反力矩
                M[i] = fixed_force * (xi - fixed_pos) + fixed_moment
                
                # 加上荷载产生的弯矩
                for load in self.loads:
                    if load['type'] == 'force' and fixed_pos <= load['position'] <= xi:
                        M[i] += load['value'] * (xi - load['position'])
                    elif load['type'] == 'moment' and fixed_pos <= load['position'] <= xi:
                        M[i] += load['value']
        
        return M, V
    
    def _calculate_continuous_internal_forces(self, x: np.ndarray, reactions: Dict) -> Tuple[np.ndarray, np.ndarray]:
        """计算连续梁的内力（简化版本）"""
        # 使用类似简支梁的方法
        return self._calculate_simply_supported_internal_forces(x, reactions)

