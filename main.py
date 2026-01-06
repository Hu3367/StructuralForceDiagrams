"""
内力图生成器 - 主程序
根据用户输入参数绘制梁结构的内力图
"""

from beam_calculator import BeamCalculator
from beam_plotter import BeamPlotter
import numpy as np
import matplotlib.pyplot as plt


def print_menu():
    """打印主菜单"""
    print("\n" + "="*60)
    print("           内力图生成器 - 梁结构内力计算与绘制")
    print("="*60)
    print("\n支持的梁类型:")
    print("  1. 简支梁 (simply_supported) - 两端铰接支撑")
    print("  2. 悬挑梁 (cantilever) - 一端固定，一端自由")
    print("  3. 连续梁 (continuous) - 多跨连续结构")
    print("\n功能:")
    print("  - 设置节点约束（铰接、刚接）")
    print("  - 设置节点荷载（集中力、集中力矩）")
    print("  - 自动计算并绘制弯矩图、剪力图、轴力图")
    print("="*60)


def get_beam_type():
    """获取梁类型"""
    print("\n请选择梁类型:")
    print("  1. 简支梁")
    print("  2. 悬挑梁")
    print("  3. 连续梁")
    
    while True:
        choice = input("\n请输入选项 (1/2/3): ").strip()
        if choice == '1':
            return 'simply_supported'
        elif choice == '2':
            return 'cantilever'
        elif choice == '3':
            return 'continuous'
        else:
            print("无效选项，请重新输入！")


def get_beam_parameters():
    """获取梁的基本参数"""
    print("\n请输入梁的基本参数:")
    
    while True:
        try:
            length = float(input("  梁的长度 (米): "))
            if length <= 0:
                print("  长度必须大于0，请重新输入！")
                continue
            break
        except ValueError:
            print("  请输入有效的数字！")
    
    while True:
        try:
            spans = int(input("  跨数 (连续梁使用，其他类型输入1): "))
            if spans < 1:
                print("  跨数必须大于等于1，请重新输入！")
                continue
            break
        except ValueError:
            print("  请输入有效的整数！")
    
    return length, spans


def setup_supports(calculator: BeamCalculator):
    """设置支撑"""
    print("\n设置支撑:")
    print("  提示: 简支梁通常两端铰接，悬挑梁通常左端固定")
    print("  输入 'done' 完成设置")
    
    while True:
        try:
            cmd = input("\n  是否添加支撑? (y/n/done): ").strip().lower()
            if cmd == 'done' or cmd == 'n':
                break
            elif cmd == 'y':
                position = float(input("    支撑位置 (米): "))
                print("    支撑类型: 1. 铰接 (hinged)  2. 刚接/固定 (fixed)")
                sup_type_choice = input("    请选择 (1/2): ").strip()
                
                if sup_type_choice == '1':
                    support_type = 'hinged'
                elif sup_type_choice == '2':
                    support_type = 'fixed'
                else:
                    print("    无效选项，跳过此支撑")
                    continue
                
                calculator.add_support(position, support_type)
                print(f"    ✓ 已添加{support_type}支撑在位置 {position} 米")
        except ValueError:
            print("    输入错误，请重新输入！")
        except Exception as e:
            print(f"    错误: {e}")


def setup_loads(calculator: BeamCalculator):
    """设置荷载"""
    print("\n设置荷载:")
    print("  输入 'done' 完成设置")
    
    while True:
        try:
            cmd = input("\n  是否添加荷载? (y/n/done): ").strip().lower()
            if cmd == 'done' or cmd == 'n':
                break
            elif cmd == 'y':
                print("    荷载类型: 1. 集中力 (force)  2. 集中力矩 (moment)")
                load_type_choice = input("    请选择 (1/2): ").strip()
                
                if load_type_choice == '1':
                    load_type = 'force'
                    value = float(input("    集中力大小 (kN, 向下为正): "))
                elif load_type_choice == '2':
                    load_type = 'moment'
                    value = float(input("    集中力矩大小 (kN·m, 顺时针为正): "))
                else:
                    print("    无效选项，跳过此荷载")
                    continue
                
                position = float(input("    荷载位置 (米): "))
                
                calculator.add_load(load_type, value, position)
                print(f"    ✓ 已添加{load_type}荷载: {value} 在位置 {position} 米")
        except ValueError:
            print("    输入错误，请重新输入！")
        except Exception as e:
            print(f"    错误: {e}")


def default_supports_for_beam_type(calculator: BeamCalculator, beam_type: str, length: float):
    """根据梁类型设置默认支撑（仅在用户未设置支撑时）"""
    if len(calculator.supports) == 0:
        if beam_type == 'simply_supported':
            # 简支梁：两端铰接
            calculator.add_support(0, 'hinged')
            calculator.add_support(length, 'hinged')
            print("\n  已自动设置简支梁默认支撑: 两端铰接")
        elif beam_type == 'cantilever':
            # 悬挑梁：左端固定
            calculator.add_support(0, 'fixed')
            print("\n  已自动设置悬挑梁默认支撑: 左端固定")


def main():
    """主函数"""
    print_menu()
    
    # 获取梁类型
    beam_type = get_beam_type()
    
    # 获取梁参数
    length, spans = get_beam_parameters()
    
    # 创建计算器
    calculator = BeamCalculator(beam_type, length, spans)
    
    # 设置默认支撑（如果用户未设置）
    default_supports_for_beam_type(calculator, beam_type, length)
    
    # 设置支撑（可选，可以添加额外支撑或修改默认值）
    print("\n提示: 如果需要修改默认支撑，请先删除现有支撑或添加新支撑")
    setup_supports(calculator)
    
    # 如果用户删除了所有支撑，重新设置默认支撑
    if len(calculator.supports) == 0:
        default_supports_for_beam_type(calculator, beam_type, length)
    
    # 设置荷载
    setup_loads(calculator)
    
    # 检查是否有荷载
    if len(calculator.loads) == 0:
        print("\n警告: 未设置任何荷载，计算结果将为零")
        response = input("是否继续? (y/n): ").strip().lower()
        if response != 'y':
            print("程序退出")
            return
    
    # 计算内力
    print("\n正在计算内力...")
    
    # 生成位置数组（高精度）
    num_points = max(500, int(length * 100))  # 每米至少100个点
    x = np.linspace(0, length, num_points)
    
    try:
        # 计算支座反力
        reactions = calculator.calculate_reactions()
        print("\n支座反力计算结果:")
        for key, value in reactions.items():
            if 'force' in value:
                print(f"  {key}端反力: {value['force']:.2f} kN")
            if 'moment' in value:
                print(f"  {key}端反力矩: {value['moment']:.2f} kN·m")
        
        # 计算内力
        M, V, N = calculator.calculate_internal_forces(x)
        
        # 打印关键值
        print("\n内力关键值:")
        print(f"  最大弯矩: {np.max(M):.2f} kN·m (位置: {x[np.argmax(M)]:.2f} m)")
        print(f"  最小弯矩: {np.min(M):.2f} kN·m (位置: {x[np.argmin(M)]:.2f} m)")
        print(f"  最大剪力: {np.max(V):.2f} kN (位置: {x[np.argmax(V)]:.2f} m)")
        print(f"  最小剪力: {np.min(V):.2f} kN (位置: {x[np.argmin(V)]:.2f} m)")
        
        # 绘制图形
        print("\n正在绘制内力图...")
        plotter = BeamPlotter(length)
        plotter.plot_internal_forces(x, M, V, N, beam_type, 
                                    calculator.loads, calculator.supports,
                                    title=f"{beam_type} 内力图")
        
        # 显示图形
        plt.show()
        
        # 询问是否保存
        save = input("\n是否保存图形? (y/n): ").strip().lower()
        if save == 'y':
            filename = input("请输入文件名 (默认: internal_forces.png): ").strip()
            if not filename:
                filename = 'internal_forces.png'
            plotter.save_figure(filename)
        
        print("\n计算完成！")
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()

