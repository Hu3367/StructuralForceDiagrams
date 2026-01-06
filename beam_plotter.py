"""
梁结构绘图模块
用于绘制弯矩图、剪力图和轴力图
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
import matplotlib
from typing import Tuple

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False


class BeamPlotter:
    """梁结构绘图器"""
    
    def __init__(self, length: float):
        """
        初始化绘图器
        
        参数:
            length: 梁的长度（米）
        """
        self.length = length
        self.fig = None
        self.axes = None
    
    def plot_internal_forces(self, x: np.ndarray, M: np.ndarray, V: np.ndarray, 
                            N: np.ndarray, beam_type: str, loads: list = None, 
                            supports: list = None, title: str = "内力图"):
        """
        绘制内力图
        
        参数:
            x: 位置数组（米）
            M: 弯矩数组（kN·m）
            V: 剪力数组（kN）
            N: 轴力数组（kN）
            beam_type: 梁类型
            loads: 荷载列表
            supports: 支撑列表
            title: 图表标题
        """
        # 创建图形，包含3个子图
        self.fig, self.axes = plt.subplots(3, 1, figsize=(12, 10))
        self.fig.suptitle(title, fontsize=16, fontweight='bold')
        
        # 绘制弯矩图
        self._plot_moment_diagram(x, M, beam_type, loads, supports)
        
        # 绘制剪力图
        self._plot_shear_diagram(x, V, beam_type, loads, supports)
        
        # 绘制轴力图
        self._plot_axial_diagram(x, N, beam_type, loads, supports)
        
        plt.tight_layout()
        return self.fig
    
    def _plot_moment_diagram(self, x: np.ndarray, M: np.ndarray, 
                            beam_type: str, loads: list, supports: list):
        """绘制弯矩图"""
        ax = self.axes[0]
        
        # 绘制弯矩曲线
        ax.plot(x, M, 'b-', linewidth=2, label='弯矩')
        ax.fill_between(x, 0, M, where=(M >= 0), alpha=0.3, color='blue', label='正弯矩')
        ax.fill_between(x, 0, M, where=(M < 0), alpha=0.3, color='red', label='负弯矩')
        
        # 添加零线
        ax.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
        
        # 标注最大值
        max_idx = np.argmax(np.abs(M))
        max_val = M[max_idx]
        max_pos = x[max_idx]
        ax.plot(max_pos, max_val, 'ro', markersize=8)
        ax.annotate(f'最大值: {max_val:.2f} kN·m\n位置: {max_pos:.2f} m',
                   xy=(max_pos, max_val), xytext=(10, 10),
                   textcoords='offset points', fontsize=9,
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
        
        ax.set_xlabel('位置 (m)', fontsize=11)
        ax.set_ylabel('弯矩 (kN·m)', fontsize=11)
        ax.set_title('弯矩图 (M图)', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='best')
        
        # 绘制梁的示意图
        self._draw_beam_schematic(ax, beam_type, loads, supports)
    
    def _plot_shear_diagram(self, x: np.ndarray, V: np.ndarray, 
                           beam_type: str, loads: list, supports: list):
        """绘制剪力图"""
        ax = self.axes[1]
        
        # 绘制剪力曲线
        ax.plot(x, V, 'g-', linewidth=2, label='剪力')
        ax.fill_between(x, 0, V, where=(V >= 0), alpha=0.3, color='green', label='正剪力')
        ax.fill_between(x, 0, V, where=(V < 0), alpha=0.3, color='orange', label='负剪力')
        
        # 添加零线
        ax.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
        
        # 标注最大值
        max_idx = np.argmax(np.abs(V))
        max_val = V[max_idx]
        max_pos = x[max_idx]
        ax.plot(max_pos, max_val, 'go', markersize=8)
        ax.annotate(f'最大值: {max_val:.2f} kN\n位置: {max_pos:.2f} m',
                   xy=(max_pos, max_val), xytext=(10, 10),
                   textcoords='offset points', fontsize=9,
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
        
        ax.set_xlabel('位置 (m)', fontsize=11)
        ax.set_ylabel('剪力 (kN)', fontsize=11)
        ax.set_title('剪力图 (V图)', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='best')
    
    def _plot_axial_diagram(self, x: np.ndarray, N: np.ndarray, 
                           beam_type: str, loads: list, supports: list):
        """绘制轴力图"""
        ax = self.axes[2]
        
        # 绘制轴力曲线
        ax.plot(x, N, 'm-', linewidth=2, label='轴力')
        ax.fill_between(x, 0, N, where=(N >= 0), alpha=0.3, color='purple', label='正轴力（拉）')
        ax.fill_between(x, 0, N, where=(N < 0), alpha=0.3, color='cyan', label='负轴力（压）')
        
        # 添加零线
        ax.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
        
        ax.set_xlabel('位置 (m)', fontsize=11)
        ax.set_ylabel('轴力 (kN)', fontsize=11)
        ax.set_title('轴力图 (N图)', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='best')
    
    def _draw_beam_schematic(self, ax, beam_type: str, loads: list, supports: list):
        """在弯矩图上绘制梁的示意图"""
        # 获取y轴范围
        ylim = ax.get_ylim()
        beam_y = ylim[0] - (ylim[1] - ylim[0]) * 0.15  # 在底部绘制
        
        # 绘制梁的轴线
        ax.plot([0, self.length], [beam_y, beam_y], 'k-', linewidth=3, label='梁轴线')
        
        # 绘制支撑
        if supports:
            for support in supports:
                pos = support['position']
                sup_type = support['type']
                if sup_type == 'hinged':
                    # 绘制铰接支撑（三角形）
                    triangle_size = (ylim[1] - ylim[0]) * 0.05
                    ax.plot([pos, pos], [beam_y, beam_y - triangle_size], 'k-', linewidth=2)
                    ax.plot([pos - triangle_size/2, pos, pos + triangle_size/2], 
                           [beam_y - triangle_size, beam_y, beam_y - triangle_size], 
                           'k-', linewidth=2)
                elif sup_type == 'fixed':
                    # 绘制固定支撑（阴影线）
                    hatch_size = (ylim[1] - ylim[0]) * 0.05
                    ax.plot([pos, pos], [beam_y, beam_y - hatch_size], 'k-', linewidth=3)
                    for i in range(3):
                        offset = hatch_size * (i + 1) / 4
                        ax.plot([pos - hatch_size/3, pos + hatch_size/3], 
                               [beam_y - offset, beam_y - offset], 'k-', linewidth=1)
        
        # 绘制荷载
        if loads:
            for load in loads:
                pos = load['position']
                load_type = load['type']
                value = load['value']
                
                if load_type == 'force':
                    # 绘制集中力（箭头）
                    arrow_length = (ylim[1] - ylim[0]) * 0.08
                    if value > 0:  # 向下
                        ax.annotate('', xy=(pos, beam_y - arrow_length), 
                                   xytext=(pos, beam_y),
                                   arrowprops=dict(arrowstyle='->', lw=2, color='red'))
                        ax.text(pos, beam_y - arrow_length * 1.2, f'{value:.1f}kN', 
                               ha='center', fontsize=8, color='red', fontweight='bold')
                    else:  # 向上
                        ax.annotate('', xy=(pos, beam_y + arrow_length), 
                                   xytext=(pos, beam_y),
                                   arrowprops=dict(arrowstyle='->', lw=2, color='blue'))
                        ax.text(pos, beam_y + arrow_length * 1.2, f'{abs(value):.1f}kN', 
                               ha='center', fontsize=8, color='blue', fontweight='bold')
                elif load_type == 'moment':
                    # 绘制集中力矩（双箭头圆弧）
                    arc_radius = (ylim[1] - ylim[0]) * 0.06
                    if value > 0:  # 顺时针
                        ax.annotate('', xy=(pos + arc_radius, beam_y), 
                                   xytext=(pos, beam_y),
                                   arrowprops=dict(arrowstyle='->', lw=2, color='purple'))
                        ax.text(pos + arc_radius * 1.5, beam_y, f'{value:.1f}kN·m', 
                               ha='left', fontsize=8, color='purple', fontweight='bold')
    
    def save_figure(self, filename: str = 'internal_forces.png', dpi: int = 300):
        """
        保存图形
        
        参数:
            filename: 文件名
            dpi: 分辨率
        """
        if self.fig is not None:
            self.fig.savefig(filename, dpi=dpi, bbox_inches='tight')
            print(f"图形已保存为: {filename}")
        else:
            print("错误: 没有可保存的图形")

