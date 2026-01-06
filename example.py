"""
快速示例脚本
演示如何使用内力图生成器
"""

from beam_calculator import BeamCalculator
from beam_plotter import BeamPlotter
import numpy as np
import matplotlib.pyplot as plt

def example_simply_supported_beam():
    """示例1: 简支梁，中间受集中力"""
    print("示例1: 简支梁，中间受集中力")
    
    # 创建计算器
    calculator = BeamCalculator('simply_supported', length=6.0)
    
    # 设置支撑（两端铰接）
    calculator.add_support(0, 'hinged')
    calculator.add_support(6.0, 'hinged')
    
    # 添加荷载：中间位置受10kN向下集中力
    calculator.add_load('force', 10.0, 3.0)
    
    # 计算
    x = np.linspace(0, 6.0, 600)
    reactions = calculator.calculate_reactions()
    print(f"左端反力: {reactions['left']['force']:.2f} kN")
    print(f"右端反力: {reactions['right']['force']:.2f} kN")
    
    M, V, N = calculator.calculate_internal_forces(x)
    
    # 绘图
    plotter = BeamPlotter(6.0)
    plotter.plot_internal_forces(x, M, V, N, 'simply_supported', 
                                calculator.loads, calculator.supports,
                                title="示例1: 简支梁内力图")
    plt.show()


def example_cantilever_beam():
    """示例2: 悬挑梁，自由端受集中力"""
    print("\n示例2: 悬挑梁，自由端受集中力")
    
    # 创建计算器
    calculator = BeamCalculator('cantilever', length=4.0)
    
    # 设置支撑（左端固定）
    calculator.add_support(0, 'fixed')
    
    # 添加荷载：自由端受5kN向下集中力
    calculator.add_load('force', 5.0, 4.0)
    
    # 计算
    x = np.linspace(0, 4.0, 400)
    reactions = calculator.calculate_reactions()
    print(f"固定端反力: {reactions['fixed']['force']:.2f} kN")
    print(f"固定端反力矩: {reactions['fixed']['moment']:.2f} kN·m")
    
    M, V, N = calculator.calculate_internal_forces(x)
    
    # 绘图
    plotter = BeamPlotter(4.0)
    plotter.plot_internal_forces(x, M, V, N, 'cantilever', 
                                calculator.loads, calculator.supports,
                                title="示例2: 悬挑梁内力图")
    plt.show()


def example_multiple_loads():
    """示例3: 简支梁，多个荷载"""
    print("\n示例3: 简支梁，多个荷载")
    
    # 创建计算器
    calculator = BeamCalculator('simply_supported', length=8.0)
    
    # 设置支撑
    calculator.add_support(0, 'hinged')
    calculator.add_support(8.0, 'hinged')
    
    # 添加多个荷载
    calculator.add_load('force', 10.0, 2.0)  # 2m处10kN
    calculator.add_load('force', 15.0, 5.0)  # 5m处15kN
    calculator.add_load('moment', 20.0, 6.0)  # 6m处20kN·m力矩
    
    # 计算
    x = np.linspace(0, 8.0, 800)
    reactions = calculator.calculate_reactions()
    print(f"左端反力: {reactions['left']['force']:.2f} kN")
    print(f"右端反力: {reactions['right']['force']:.2f} kN")
    
    M, V, N = calculator.calculate_internal_forces(x)
    
    # 绘图
    plotter = BeamPlotter(8.0)
    plotter.plot_internal_forces(x, M, V, N, 'simply_supported', 
                                calculator.loads, calculator.supports,
                                title="示例3: 多荷载简支梁内力图")
    plt.show()


if __name__ == "__main__":
    print("="*60)
    print("内力图生成器 - 快速示例")
    print("="*60)
    
    # 运行示例
    try:
        example_simply_supported_beam()
        # example_cantilever_beam()
        # example_multiple_loads()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()

