"""
内力图生成器 - GUI主程序
基于anaStruct的图形用户界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from beam_anastruct import BeamAnastruct
import numpy as np


class BeamAnalysisGUI:
    """梁结构分析GUI"""
    
    def __init__(self, root):
        self.root = root
        self.language = 'zh'  # 默认中文
        self.beam_analyzer = None
        self.fig = None
        self.canvas = None
        
        # 语言字典
        self.texts = {
            'zh': {
                'title': '内力图生成器',
                'beam_type': '梁类型',
                'length': '梁长度 (m)',
                'spans': '跨数',
                'support': '支撑',
                'support_pos': '支撑位置 (m)',
                'support_type': '支撑类型',
                'load': '荷载',
                'load_type': '荷载类型',
                'load_value': '荷载大小',
                'load_pos': '荷载位置 (m)',
                'add_support': '添加支撑',
                'add_load': '添加荷载',
                'remove': '删除',
                'calculate': '计算并绘制',
                'clear': '清空',
                'language': '语言',
                'supports_list': '支撑列表',
                'loads_list': '荷载列表',
                'simply_supported': '简支梁',
                'cantilever': '悬挑梁',
                'continuous': '连续梁',
                'hinged': '铰接',
                'fixed': '固定',
                'force': '集中力 (kN)',
                'moment': '集中力矩 (kN·m)',
                'reactions': '支座反力',
                'error': '错误',
                'success': '成功',
                'invalid_input': '输入无效',
                'no_beam': '请先创建梁结构',
                'no_loads': '请至少添加一个荷载'
            },
            'en': {
                'title': 'Internal Force Diagram Generator',
                'beam_type': 'Beam Type',
                'length': 'Length (m)',
                'spans': 'Spans',
                'support': 'Support',
                'support_pos': 'Support Position (m)',
                'support_type': 'Support Type',
                'load': 'Load',
                'load_type': 'Load Type',
                'load_value': 'Load Value',
                'load_pos': 'Load Position (m)',
                'add_support': 'Add Support',
                'add_load': 'Add Load',
                'remove': 'Remove',
                'calculate': 'Calculate & Plot',
                'clear': 'Clear',
                'language': 'Language',
                'supports_list': 'Supports List',
                'loads_list': 'Loads List',
                'simply_supported': 'Simply Supported',
                'cantilever': 'Cantilever',
                'continuous': 'Continuous',
                'hinged': 'Hinged',
                'fixed': 'Fixed',
                'force': 'Force (kN)',
                'moment': 'Moment (kN·m)',
                'reactions': 'Reactions',
                'error': 'Error',
                'success': 'Success',
                'invalid_input': 'Invalid Input',
                'no_beam': 'Please create beam structure first',
                'no_loads': 'Please add at least one load'
            }
        }
        
        # 数据存储
        self.supports = []
        self.loads = []
        
        self.setup_ui()
        self.update_language()
    
    def t(self, key: str) -> str:
        """获取翻译文本"""
        return self.texts[self.language].get(key, key)
    
    def setup_ui(self):
        """设置UI界面"""
        self.root.title(self.t('title'))
        self.root.geometry('1400x900')  # 增大窗口尺寸
        
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # 左侧控制面板容器（带滚动条）
        left_container = ttk.Frame(main_frame)
        left_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        left_container.columnconfigure(0, weight=1)
        left_container.rowconfigure(0, weight=1)
        
        # 创建Canvas和Scrollbar用于滚动
        canvas = tk.Canvas(left_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 左侧控制面板
        control_frame = ttk.LabelFrame(scrollable_frame, text=self.t('title'), padding="10")
        control_frame.pack(fill=tk.BOTH, expand=True)
        
        # 布局Canvas和Scrollbar
        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        left_container.columnconfigure(0, weight=1)
        left_container.rowconfigure(0, weight=1)
        
        # 鼠标滚轮支持
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # 语言切换
        lang_frame = ttk.Frame(control_frame)
        lang_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(lang_frame, text=self.t('language') + ':').pack(side=tk.LEFT)
        self.lang_var = tk.StringVar(value='zh')
        lang_combo = ttk.Combobox(lang_frame, textvariable=self.lang_var, 
                                  values=['zh', 'en'], state='readonly', width=10)
        lang_combo.pack(side=tk.LEFT, padx=5)
        lang_combo.bind('<<ComboboxSelected>>', self.on_language_change)
        
        # 梁类型
        ttk.Label(control_frame, text=self.t('beam_type') + ':').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.beam_type_var = tk.StringVar(value='simply_supported')
        self.beam_type_combo = ttk.Combobox(control_frame, textvariable=self.beam_type_var,
                                      values=['simply_supported', 'cantilever', 'continuous'],
                                      state='readonly', width=20)
        self.beam_type_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        self._update_beam_type_combo()
        
        # 梁长度
        ttk.Label(control_frame, text=self.t('length') + ':').grid(row=2, column=0, sticky=tk.W, pady=5)
        self.length_var = tk.StringVar(value='6.0')
        ttk.Entry(control_frame, textvariable=self.length_var, width=20).grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # 跨数
        ttk.Label(control_frame, text=self.t('spans') + ':').grid(row=3, column=0, sticky=tk.W, pady=5)
        self.spans_var = tk.StringVar(value='1')
        ttk.Entry(control_frame, textvariable=self.spans_var, width=20).grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # 创建梁按钮
        ttk.Button(control_frame, text='创建梁', command=self.create_beam).grid(row=4, column=0, columnspan=2, pady=10)
        
        # 分隔线
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 支撑设置（可选，梁创建时已有默认支撑）
        support_frame = ttk.LabelFrame(control_frame, text=self.t('support') + ' (可选，已有默认支撑)', padding="5")
        support_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(support_frame, text=self.t('support_pos') + ':').grid(row=0, column=0, sticky=tk.W)
        self.support_pos_var = tk.StringVar()
        ttk.Entry(support_frame, textvariable=self.support_pos_var, width=15).grid(row=0, column=1, padx=5)
        
        ttk.Label(support_frame, text=self.t('support_type') + ':').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.support_type_var = tk.StringVar(value='hinged')
        self.support_type_combo = ttk.Combobox(support_frame, textvariable=self.support_type_var,
                                          values=['hinged', 'fixed'], state='readonly', width=15)
        self.support_type_combo.grid(row=1, column=1, padx=5, pady=5)
        self._update_support_type_combo()
        
        ttk.Button(support_frame, text=self.t('add_support'), command=self.add_support).grid(row=2, column=0, columnspan=2, pady=5)
        
        # 支撑列表
        ttk.Label(control_frame, text=self.t('supports_list') + ':').grid(row=7, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        self.supports_listbox = tk.Listbox(control_frame, height=4)
        self.supports_listbox.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text=self.t('remove'), command=self.remove_support).grid(row=9, column=0, columnspan=2, pady=5)
        
        # 荷载设置
        load_frame = ttk.LabelFrame(control_frame, text=self.t('load') + ' (可添加多个荷载)', padding="5")
        load_frame.grid(row=10, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(load_frame, text=self.t('load_type') + ':').grid(row=0, column=0, sticky=tk.W)
        self.load_type_var = tk.StringVar(value='force')
        self.load_type_combo = ttk.Combobox(load_frame, textvariable=self.load_type_var,
                                      values=['force', 'moment'], state='readonly', width=15)
        self.load_type_combo.grid(row=0, column=1, padx=5)
        self._update_load_type_combo()
        
        ttk.Label(load_frame, text=self.t('load_value') + ':').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.load_value_var = tk.StringVar()
        ttk.Entry(load_frame, textvariable=self.load_value_var, width=15).grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(load_frame, text=self.t('load_pos') + ':').grid(row=2, column=0, sticky=tk.W, pady=5)
        self.load_pos_var = tk.StringVar()
        ttk.Entry(load_frame, textvariable=self.load_pos_var, width=15).grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Button(load_frame, text=self.t('add_load'), command=self.add_load).grid(row=3, column=0, columnspan=2, pady=5)
        
        # 荷载列表
        ttk.Label(control_frame, text=self.t('loads_list') + ' (可添加多个):').grid(row=11, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        self.loads_listbox = tk.Listbox(control_frame, height=5)
        self.loads_listbox.grid(row=12, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text=self.t('remove'), command=self.remove_load).grid(row=13, column=0, columnspan=2, pady=5)
        
        # 计算按钮（大按钮，突出显示，使用更大的样式）
        calc_button_frame = ttk.Frame(control_frame)
        calc_button_frame.grid(row=14, column=0, columnspan=2, pady=20, sticky=(tk.W, tk.E))
        calc_button = tk.Button(calc_button_frame, text=self.t('calculate'), 
                                command=self.calculate_and_plot,
                                font=('Arial', 12, 'bold'),
                                bg='#4CAF50', fg='white',
                                relief=tk.RAISED, bd=3,
                                cursor='hand2',
                                activebackground='#45a049')
        calc_button.pack(fill=tk.X, expand=True, ipady=10)
        
        # 清空按钮
        ttk.Button(control_frame, text=self.t('clear'), command=self.clear_all).grid(row=15, column=0, columnspan=2, pady=5)
        
        # 右侧绘图区域
        plot_frame = ttk.Frame(main_frame)
        plot_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        plot_frame.columnconfigure(0, weight=1)
        plot_frame.rowconfigure(0, weight=1)
        
        # 创建matplotlib图形
        self.fig, self.axes = plt.subplots(3, 1, figsize=(10, 8))
        self.fig.patch.set_facecolor('white')
        
        # 创建canvas容器（使用pack布局，用于工具栏）
        canvas_container = tk.Frame(plot_frame)
        canvas_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        canvas_container.columnconfigure(0, weight=1)
        canvas_container.rowconfigure(0, weight=1)
        
        # 创建canvas
        self.canvas = FigureCanvasTkAgg(self.fig, canvas_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # 工具栏（使用pack布局）
        toolbar = NavigationToolbar2Tk(self.canvas, canvas_container)
        toolbar.update()
        toolbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 结果文本框
        result_frame = ttk.LabelFrame(main_frame, text=self.t('reactions'), padding="5")
        result_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        result_frame.columnconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, height=6, width=80)
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
    
    def _update_beam_type_combo(self):
        """更新梁类型下拉框"""
        if hasattr(self, 'beam_type_combo'):
            # 保持内部值不变，只更新显示
            current = self.beam_type_var.get()
            self.beam_type_combo['values'] = ('simply_supported', 'cantilever', 'continuous')
            self.beam_type_var.set(current)
    
    def _update_support_type_combo(self):
        """更新支撑类型下拉框"""
        if hasattr(self, 'support_type_combo'):
            current = self.support_type_var.get()
            self.support_type_combo['values'] = ('hinged', 'fixed')
            self.support_type_var.set(current)
    
    def _update_load_type_combo(self):
        """更新荷载类型下拉框"""
        if hasattr(self, 'load_type_combo'):
            current = self.load_type_var.get()
            self.load_type_combo['values'] = ('force', 'moment')
            self.load_type_var.set(current)
    
    def update_language(self):
        """更新界面语言"""
        # 更新下拉框（虽然值不变，但可以更新显示文本）
        self._update_beam_type_combo()
        self._update_support_type_combo()
        self._update_load_type_combo()
    
    def on_language_change(self, event=None):
        """语言切换事件"""
        self.language = self.lang_var.get()
        if self.beam_analyzer:
            self.beam_analyzer.set_language(self.language)
        self.update_language()
    
    def create_beam(self):
        """创建梁结构"""
        try:
            beam_type = self.beam_type_var.get()
            length = float(self.length_var.get())
            spans = int(self.spans_var.get())
            
            if length <= 0:
                messagebox.showerror(self.t('error'), self.t('invalid_input'))
                return
            
            self.beam_analyzer = BeamAnastruct(language=self.language)
            self.beam_analyzer.create_beam(beam_type, length, spans)
            
            # 清空列表
            self.supports = []
            self.loads = []
            self.supports_listbox.delete(0, tk.END)
            self.loads_listbox.delete(0, tk.END)
            
            messagebox.showinfo(self.t('success'), '梁结构创建成功！')
        except ValueError as e:
            messagebox.showerror(self.t('error'), f"{self.t('invalid_input')}: {str(e)}")
    
    def add_support(self):
        """添加支撑"""
        if not self.beam_analyzer:
            messagebox.showerror(self.t('error'), self.t('no_beam'))
            return
        
        try:
            position = float(self.support_pos_var.get())
            support_type = self.support_type_var.get()
            
            self.beam_analyzer.add_support(position, support_type)
            
            # 添加到列表
            support_type_text = self.t('hinged') if support_type == 'hinged' else self.t('fixed')
            support_text = f"{support_type_text} @ {position:.2f}m"
            self.supports.append({'position': position, 'type': support_type})
            self.supports_listbox.insert(tk.END, support_text)
            
            self.support_pos_var.set('')
        except ValueError as e:
            messagebox.showerror(self.t('error'), f"{self.t('invalid_input')}: {str(e)}")
    
    def remove_support(self):
        """删除支撑"""
        selection = self.supports_listbox.curselection()
        if selection:
            index = selection[0]
            self.supports_listbox.delete(index)
            self.supports.pop(index)
            # 重新创建梁（简化处理）
            if self.beam_analyzer:
                self._recreate_beam()
    
    def add_load(self):
        """添加荷载"""
        if not self.beam_analyzer:
            messagebox.showerror(self.t('error'), self.t('no_beam'))
            return
        
        try:
            load_type = self.load_type_var.get()
            value_str = self.load_value_var.get().strip()
            position_str = self.load_pos_var.get().strip()
            
            if not value_str or not position_str:
                messagebox.showerror(self.t('error'), "请输入荷载大小和位置！")
                return
            
            value = float(value_str)
            position = float(position_str)
            
            self.beam_analyzer.add_load(load_type, value, position)
            
            # 添加到列表
            load_type_text = self.t('force') if load_type == 'force' else self.t('moment')
            load_text = f"{load_type_text}: {value:.2f} @ {position:.2f}m"
            self.loads.append({'type': load_type, 'value': value, 'position': position})
            self.loads_listbox.insert(tk.END, load_text)
            
            # 清空输入框，准备添加下一个荷载
            self.load_value_var.set('')
            self.load_pos_var.set('')
            
            # 提示用户可以继续添加
            # messagebox.showinfo("提示", f"已添加荷载！\n当前共有 {len(self.loads)} 个荷载。\n可以继续添加更多荷载，或点击'计算并绘制'按钮生成图表。")
        except ValueError as e:
            messagebox.showerror(self.t('error'), f"{self.t('invalid_input')}: {str(e)}")
    
    def remove_load(self):
        """删除荷载"""
        selection = self.loads_listbox.curselection()
        if selection:
            index = selection[0]
            self.loads_listbox.delete(index)
            self.loads.pop(index)
            # 重新创建梁（简化处理）
            if self.beam_analyzer:
                self._recreate_beam()
    
    def _recreate_beam(self):
        """重新创建梁（用于删除支撑或荷载后）"""
        if not self.beam_analyzer:
            return
        
        beam_type = self.beam_analyzer.beam_type
        length = self.beam_analyzer.length
        spans = 1  # 简化处理
        
        self.beam_analyzer.create_beam(beam_type, length, spans)
        
        # 重新添加支撑和荷载
        for support in self.supports:
            self.beam_analyzer.add_support(support['position'], support['type'])
        
        for load in self.loads:
            self.beam_analyzer.add_load(load['type'], load['value'], load['position'])
    
    def calculate_and_plot(self):
        """计算并绘制"""
        if not self.beam_analyzer:
            messagebox.showerror(self.t('error'), "请先创建梁结构！\n点击'创建梁'按钮。")
            return
        
        if len(self.loads) == 0:
            messagebox.showerror(self.t('error'), "请至少添加一个荷载！\n在'荷载'区域输入荷载信息并点击'添加荷载'。")
            return
        
        try:
            # 求解
            self.beam_analyzer.solve()
            
            # 清空现有图形
            for ax in self.axes:
                ax.clear()
            
            # 绘制
            self.beam_analyzer.plot_moment(ax=self.axes[0], show_values=False)
            self.beam_analyzer.plot_shear(ax=self.axes[1], show_values=False)
            self.beam_analyzer.plot_axial(ax=self.axes[2], show_values=False)
            
            # 更新canvas
            self.canvas.draw()
            
            # 显示支座反力
            reactions = self.beam_analyzer.get_reactions()
            result_text = f"{self.t('reactions')}:\n"
            if reactions:
                for node_id, reaction in reactions.items():
                    result_text += f"Node {node_id}: Fx={reaction.get('Fx', 0):.2f} kN, "
                    result_text += f"Fy={reaction.get('Fy', 0):.2f} kN, "
                    result_text += f"Ty={reaction.get('Ty', 0):.2f} kN·m\n"
            else:
                # 尝试从anaStruct直接获取
                try:
                    if hasattr(self.beam_analyzer.ss, 'reaction_forces'):
                        for node_id, forces in self.beam_analyzer.ss.reaction_forces.items():
                            if isinstance(forces, dict):
                                result_text += f"Node {node_id}: Fx={forces.get('Fx', 0):.2f} kN, "
                                result_text += f"Fy={forces.get('Fy', 0):.2f} kN, "
                                result_text += f"Ty={forces.get('Ty', 0):.2f} kN·m\n"
                            else:
                                result_text += f"Node {node_id}: {forces}\n"
                except:
                    result_text += "无法获取支座反力信息\n"
            
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(1.0, result_text)
            
        except Exception as e:
            messagebox.showerror(self.t('error'), f"计算错误: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def clear_all(self):
        """清空所有"""
        self.beam_analyzer = None
        self.supports = []
        self.loads = []
        self.supports_listbox.delete(0, tk.END)
        self.loads_listbox.delete(0, tk.END)
        
        for ax in self.axes:
            ax.clear()
        self.canvas.draw()
        
        self.result_text.delete(1.0, tk.END)


def main():
    """主函数"""
    root = tk.Tk()
    app = BeamAnalysisGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

