import customtkinter as ctk
from tkinter import messagebox
import tkinter as tk
from tkinter import ttk
import platform
import csv
import os
import sys
import shutil
from PIL import Image, ImageTk
try:
    from rdkit import Chem
    from rdkit.Chem import Draw
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False

def _is_frozen():
    return bool(getattr(sys, "frozen", False)) or "__compiled__" in globals()

def _base_dir():
    if _is_frozen():
        main_file = globals().get("__file__")
        if main_file:
            try:
                return os.path.dirname(os.path.abspath(main_file))
            except Exception:
                pass
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def _resource_path(relative_path):
    if _is_frozen() and hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(_base_dir(), relative_path)

def _user_data_dir(app_name):
    appdata = os.getenv("APPDATA")
    if appdata:
        return os.path.join(appdata, app_name)
    return os.path.join(os.path.expanduser("~"), app_name)

class RMCApp:
    # 语言包定义
    LANG = {
        "CN": {
            "title": "RMC - 投料量计算器",
            "substrate_title": "底物参数设定",
            "ph_sub_name": "底物名称",
            "ph_sub_mw": "分子量 (MW)",
            "ph_sub_mass": "投料质量",
            "ph_sub_purity": "含量 (0-1)",
            "calc_btn": "刷新计算",
            "col_name": "名称",
            "col_mw": "分子量",
            "col_density": "密度(g/mL)",
            "col_purity": "含量",
            "col_eq": "当量",
            "col_mass": "投料质量",
            "col_vol": "投料体积",
            "col_mmol": "mmol",
            "add_title": "添加新试剂",
            "ph_name": "试剂名称",
            "ph_mw": "分子量 (MW)",
            "ph_density": "密度 (g/mL)",
            "ph_purity": "含量 (0-1)",
            "ph_eq": "当量 (eq)",
            "add_btn": "添加 (Enter)",
            "copy_btn": "复制表格内容",
            "clear_btn": "清空列表",
            "status_ready": "就绪",
            "search_title": "化合物查询",
            "search_ph": "输入 CAS 号查询",
            "search_btn": "搜索",
            "op_title": "操作",
            "op_set_sub": "设为底物",
            "op_fill": "填入试剂栏",
            "op_modify": "修改信息",
            "res_name": "名称: -",
            "res_mw": "MW: -",
            "res_density": "密度: -",
            "res_cas": "CAS: -",
            "res_unit": "单位: -",
            "res_inchikey": "InChIKey: -",
            "lang_btn": "English"
        },
        "EN": {
            "title": "RMC - Reagent Calculator",
            "substrate_title": "Substrate Settings",
            "ph_sub_name": "Substrate Name",
            "ph_sub_mw": "MW (g/mol)",
            "ph_sub_mass": "Mass",
            "ph_sub_purity": "Purity (0-1)",
            "calc_btn": "Calculate",
            "col_name": "Name",
            "col_mw": "MW",
            "col_density": "Density(g/mL)",
            "col_purity": "Purity",
            "col_eq": "Eq",
            "col_mass": "Mass Needed",
            "col_vol": "Vol Needed",
            "col_mmol": "mmol",
            "add_title": "Add Reagent",
            "ph_name": "Reagent Name",
            "ph_mw": "MW",
            "ph_density": "Density (g/mL)",
            "ph_purity": "Purity (0-1)",
            "ph_eq": "Eq",
            "add_btn": "Add (Enter)",
            "copy_btn": "Copy Table",
            "clear_btn": "Clear All",
            "status_ready": "Ready",
            "search_title": "Compound Search",
            "search_ph": "Enter CAS No.",
            "search_btn": "Search",
            "op_title": "Actions",
            "op_set_sub": "Set as Substrate",
            "op_fill": "Fill Reagent",
            "op_modify": "Modify Info",
            "res_name": "Name: -",
            "res_mw": "MW: -",
            "res_density": "Density: -",
            "res_cas": "CAS: -",
            "res_unit": "Unit: -",
            "res_inchikey": "InChIKey: -",
            "lang_btn": "中文"
        }
    }

    def __init__(self, root):
        self.root = root
        self.current_lang = "CN" # 默认中文
        self.root.title(self.LANG[self.current_lang]["title"])
        self.root.geometry("1400x700")  # 增加宽度以容纳新列
        # 绑定 F11 全屏切换
        self.root.bind("<F11>", self.toggle_fullscreen)
        
        # 延迟设置窗口状态（解决启动时全屏/最大化可能失效的问题）
        self.root.after(200, self.set_initial_window_state)
        
        # 设置主题
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # 配置主窗口布局权重
        self.root.grid_columnconfigure(0, weight=3) # 左侧主要区域
        self.root.grid_columnconfigure(1, weight=1) # 右侧查询区域
        self.root.grid_rowconfigure(0, weight=1)

        # 创建左侧主容器
        self.left_container = ctk.CTkFrame(self.root, fg_color="transparent")
        self.left_container.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.left_container.grid_columnconfigure(0, weight=1)
        self.left_container.grid_rowconfigure(1, weight=1)

        # ---------------------------------------------------------
        # 左侧 1. 顶部区域：底物信息 (Card Style)
        # ---------------------------------------------------------
        self.frame_top = ctk.CTkFrame(self.left_container, corner_radius=10)
        self.frame_top.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        
        # 标题
        self.lbl_substrate_title = ctk.CTkLabel(self.frame_top, text=self.LANG[self.current_lang]["substrate_title"], font=("Microsoft YaHei", 14, "bold"))
        self.lbl_substrate_title.pack(anchor="w", padx=15, pady=(10, 5))
        
        # 底物输入容器
        self.frame_base_inputs = ctk.CTkFrame(self.frame_top, fg_color="transparent")
        self.frame_base_inputs.pack(fill="x", padx=5, pady=(0, 10))

        # 底物名称 (Placeholder 风格)
        self.base_name = ctk.CTkEntry(self.frame_base_inputs, placeholder_text=self.LANG[self.current_lang]["ph_sub_name"], width=160)
        self.base_name.grid(row=0, column=0, padx=(10, 5), pady=10)

        # 分子量
        self.base_mw = ctk.CTkEntry(self.frame_base_inputs, placeholder_text=self.LANG[self.current_lang]["ph_sub_mw"], width=100)
        self.base_mw.grid(row=0, column=1, padx=(10, 5), pady=10)

        # 投料质量
        self.base_mass = ctk.CTkEntry(self.frame_base_inputs, placeholder_text=self.LANG[self.current_lang]["ph_sub_mass"], width=100)
        self.base_mass.grid(row=0, column=2, padx=(10, 5), pady=10)

        # 单位选择
        self.base_mass_unit = ctk.CTkOptionMenu(self.frame_base_inputs, values=["g", "mg", "kg"], width=70, command=self.on_unit_change)
        self.base_mass_unit.set("g")
        self.base_mass_unit.grid(row=0, column=3, padx=5, pady=10)

        # 含量
        self.base_purity = ctk.CTkEntry(self.frame_base_inputs, placeholder_text=self.LANG[self.current_lang]["ph_sub_purity"], width=90)
        self.base_purity.grid(row=0, column=4, padx=(10, 5), pady=10)
        # self.base_purity.insert(0, "1.0") # 默认值 (移除默认值以显示Placeholder)

        # 计算按钮
        self.btn_calculate = ctk.CTkButton(self.frame_base_inputs, text=self.LANG[self.current_lang]["calc_btn"], width=100, command=self.calculate, fg_color="#2CC985", hover_color="#22A36B")
        self.btn_calculate.grid(row=0, column=5, padx=15, pady=10)

        # 语言切换按钮
        self.btn_lang = ctk.CTkButton(self.frame_base_inputs, text=self.LANG[self.current_lang]["lang_btn"], width=80, command=self.toggle_language, fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.btn_lang.grid(row=0, column=6, padx=15, pady=10)


        # ---------------------------------------------------------
        # 左侧 2. 中间区域：试剂列表 (Treeview)
        # ---------------------------------------------------------
        self.frame_table = ctk.CTkFrame(self.left_container, corner_radius=10)
        self.frame_table.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        self.frame_table.grid_columnconfigure(0, weight=1)
        self.frame_table.grid_rowconfigure(0, weight=1)

        self.setup_treeview_style()

        # 更新表头，加入含量(Purity)
        self.columns = ("col_name", "col_mw", "col_density", "col_purity", "col_eq", "col_mass", "col_vol", "col_mmol")
        self.tree = ttk.Treeview(self.frame_table, columns=self.columns, show="headings", style="Custom.Treeview")
        
        self.update_tree_headings() # 初始化表头文本

        col_widths = [180, 80, 80, 60, 60, 100, 100, 80]
        for col, width in zip(self.columns, col_widths):
            self.tree.column(col, width=width, anchor="center")

        self.scrollbar_y = ctk.CTkScrollbar(self.frame_table, orientation="vertical", command=self.tree.yview)
        self.scrollbar_x = ctk.CTkScrollbar(self.frame_table, orientation="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=(10, 0))
        self.scrollbar_y.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=(10, 0))
        self.scrollbar_x.grid(row=1, column=0, sticky="ew", padx=(10, 0), pady=(0, 10))

        self.create_context_menu()
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Delete>", lambda e: self.delete_selected_reagent())

        # ---------------------------------------------------------
        # 左侧 3. 底部区域：操作与录入
        # ---------------------------------------------------------
        self.frame_bottom = ctk.CTkFrame(self.left_container, corner_radius=10)
        self.frame_bottom.grid(row=2, column=0, padx=10, pady=(5, 10), sticky="ew")

        self.lbl_add_title = ctk.CTkLabel(self.frame_bottom, text=self.LANG[self.current_lang]["add_title"], font=("Microsoft YaHei", 14, "bold"))
        self.lbl_add_title.pack(anchor="w", padx=15, pady=(10, 5))

        self.frame_inputs = ctk.CTkFrame(self.frame_bottom, fg_color="transparent")
        self.frame_inputs.pack(fill="x", padx=5, pady=(0, 10))

        self.input_widgets = []
        self.reagent_name = self.create_input_field(self.frame_inputs, 0, self.LANG[self.current_lang]["ph_name"], width=160)
        self.reagent_mw = self.create_input_field(self.frame_inputs, 1, self.LANG[self.current_lang]["ph_mw"], width=90)
        self.reagent_density = self.create_input_field(self.frame_inputs, 2, self.LANG[self.current_lang]["ph_density"], width=90)
        self.reagent_purity = self.create_input_field(self.frame_inputs, 3, self.LANG[self.current_lang]["ph_purity"], width=90) # 新增含量输入
        self.reagent_eq = self.create_input_field(self.frame_inputs, 4, self.LANG[self.current_lang]["ph_eq"], width=90)

        self.btn_add = ctk.CTkButton(self.frame_inputs, text=self.LANG[self.current_lang]["add_btn"], command=self.add_reagent, width=120)
        self.btn_add.grid(row=0, column=10, padx=10, pady=10)
        
        self.frame_tools = ctk.CTkFrame(self.frame_bottom, fg_color="transparent")
        self.frame_tools.pack(fill="x", padx=15, pady=(0, 10))
        
        self.btn_copy = ctk.CTkButton(self.frame_tools, text=self.LANG[self.current_lang]["copy_btn"], command=self.copy_table_to_clipboard, 
                                      fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.btn_copy.pack(side="right", padx=5)
        
        self.btn_clear = ctk.CTkButton(self.frame_tools, text=self.LANG[self.current_lang]["clear_btn"], command=self.clear_table, 
                                       fg_color="transparent", border_width=1, text_color="#FF5555", hover_color="#FEE")
        self.btn_clear.pack(side="right", padx=5)
        
        self.lbl_status = ctk.CTkLabel(self.frame_tools, text=self.LANG[self.current_lang]["status_ready"], text_color="gray")
        self.lbl_status.pack(side="left", padx=5)

        # ---------------------------------------------------------
        # 右侧：数据库查询区域
        # ---------------------------------------------------------
        self.frame_right = ctk.CTkFrame(self.root, corner_radius=10)
        self.frame_right.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        
        self.create_search_panel()

        # 绑定快捷键
        self.root.bind('<Return>', self.on_enter_pressed)
        
        # 加载数据库
        self.reagent_db = []
        self.db_read_path, self.db_write_path = self.resolve_db_paths()
        self.load_database()

    def resolve_db_paths(self):
        filename = "reagents_db.csv"
        if _is_frozen():
            user_dir = _user_data_dir("RMC")
            os.makedirs(user_dir, exist_ok=True)
            user_db = os.path.join(user_dir, filename)
            bundled_candidates = [_resource_path(filename), os.path.join(_base_dir(), filename)]
            bundled_db = next((p for p in bundled_candidates if os.path.exists(p)), bundled_candidates[0])
            if (not os.path.exists(user_db)) and os.path.exists(bundled_db):
                try:
                    shutil.copy2(bundled_db, user_db)
                except Exception:
                    pass
            read_path = user_db if os.path.exists(user_db) else bundled_db
            return read_path, user_db
        script_db = os.path.join(_base_dir(), filename)
        return script_db, script_db

    def create_input_field(self, parent, col, placeholder, width):
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, width=width)
        entry.grid(row=0, column=col*2, padx=(5, 5), pady=10)
        self.input_widgets.append(entry)
        return entry

    def setup_treeview_style(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Custom.Treeview",
                        background="#FFFFFF",
                        foreground="black",
                        rowheight=60,
                        fieldbackground="#FFFFFF",
                        font=("Microsoft YaHei", 18)) # 稍微调小一点字体以适应更多列
        style.configure("Custom.Treeview.Heading",
                        background="#E6E6E6",
                        foreground="#333333",
                        font=("Microsoft YaHei", 18, "bold"),
                        relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", "#3B8ED0")],
                  foreground=[("selected", "white")])
        style.layout("Custom.Treeview", [('Custom.Treeview.treearea', {'sticky': 'nswe'})])

    def create_context_menu(self):
        # 增大右键菜单字体
        menu_font = ("Microsoft YaHei", 14)
        self.menu = tk.Menu(self.root, tearoff=0, font=menu_font)
        self.menu.add_command(label="删除选中 (Del)", command=self.delete_selected_reagent)
        self.menu.add_command(label="修改选中", command=self.modify_selected_reagent)
        self.menu.add_separator()
        self.menu.add_command(label="复制该行", command=self.copy_selected_row)
        self.menu.add_separator()
        self.menu.add_command(label="保存到数据库", command=self.save_selection_to_db)

    def show_context_menu(self, event):
        row = self.tree.identify_row(event.y)
        if row:
            self.tree.selection_set(row)
            self.menu.post(event.x_root, event.y_root)

    def on_enter_pressed(self, event):
        focus = self.root.focus_get()
        # 试剂输入区回车 -> 添加
        if focus in [self.reagent_name._entry, self.reagent_mw._entry, self.reagent_density._entry, self.reagent_purity._entry, self.reagent_eq._entry]:
            self.add_reagent()
        # 底物输入区回车 -> 计算
        elif focus in [self.base_name._entry, self.base_mw._entry, self.base_mass._entry, self.base_purity._entry]:
            self.calculate()
        # 搜索框回车 -> 搜索
        elif hasattr(self, 'entry_search') and focus == self.entry_search._entry:
            self.search_db()

    # ---------------------------------------------------------
    # 数据库查询相关逻辑
    # ---------------------------------------------------------
    def load_database(self):
        csv_path = self.db_read_path
        if not os.path.exists(csv_path):
            self.lbl_status.configure(text=f"未找到数据库文件，查询功能不可用: {csv_path}", text_color="orange")
            return

        try:
            with open(csv_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                # 兼容旧版和新版CSV (新版含有 UNIT, INCHI_KEY, SMILES, CAS_ref 等)
                self.reagent_db = [row for row in reader]
            self.lbl_status.configure(text=f"数据库已加载: {len(self.reagent_db)} 条记录", text_color="green")
        except Exception as e:
            self.lbl_status.configure(text=f"数据库加载失败: {str(e)}", text_color="red")

    def create_search_panel(self):
        # 标题
        self.lbl_search_title = ctk.CTkLabel(self.frame_right, text=self.LANG[self.current_lang]["search_title"], font=("Microsoft YaHei", 14, "bold"))
        self.lbl_search_title.pack(pady=(15, 10))
        
        # 搜索框
        self.entry_search = ctk.CTkEntry(self.frame_right, placeholder_text=self.LANG[self.current_lang]["search_ph"])
        self.entry_search.pack(padx=10, pady=5, fill="x")
        
        self.btn_search = ctk.CTkButton(self.frame_right, text=self.LANG[self.current_lang]["search_btn"], command=self.search_db)
        self.btn_search.pack(padx=10, pady=5, fill="x")

        # 结果显示区
        self.frame_results = ctk.CTkFrame(self.frame_right, fg_color="transparent")
        self.frame_results.pack(padx=10, pady=10, fill="both", expand=True)

        # 结果详情标签 (动态更新)
        self.lbl_res_name = ctk.CTkLabel(self.frame_results, text=self.LANG[self.current_lang]["res_name"], anchor="w")
        self.lbl_res_name.pack(fill="x", pady=2)
        
        self.lbl_res_mw = ctk.CTkLabel(self.frame_results, text=self.LANG[self.current_lang]["res_mw"], anchor="w")
        self.lbl_res_mw.pack(fill="x", pady=2)
        
        self.lbl_res_density = ctk.CTkLabel(self.frame_results, text=self.LANG[self.current_lang]["res_density"], anchor="w")
        self.lbl_res_density.pack(fill="x", pady=2)

        self.lbl_res_cas = ctk.CTkLabel(self.frame_results, text=self.LANG[self.current_lang]["res_cas"], anchor="w")
        self.lbl_res_cas.pack(fill="x", pady=2)

        # 新增: 密度单位 和 INCHI_KEY
        self.lbl_res_unit = ctk.CTkLabel(self.frame_results, text=self.LANG[self.current_lang]["res_unit"], anchor="w")
        self.lbl_res_unit.pack(fill="x", pady=2)

        self.lbl_res_inchikey = ctk.CTkLabel(self.frame_results, text=self.LANG[self.current_lang]["res_inchikey"], anchor="w", justify="left", wraplength=200) # 允许换行且左对齐
        self.lbl_res_inchikey.pack(fill="x", pady=2)

        # 结构式图片显示区域
        self.lbl_structure = ctk.CTkLabel(self.frame_results, text="")
        self.lbl_structure.pack(pady=10)
        self.structure_ctk_image = None

        # 暂存当前查询结果
        self.current_search_result = None

        # 操作按钮
        self.lbl_op_title = ctk.CTkLabel(self.frame_right, text=self.LANG[self.current_lang]["op_title"], font=("Microsoft YaHei", 12, "bold"))
        self.lbl_op_title.pack(pady=(10, 5))
        
        self.btn_set_substrate = ctk.CTkButton(self.frame_right, text=self.LANG[self.current_lang]["op_set_sub"], command=self.set_as_substrate, state="disabled", fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.btn_set_substrate.pack(padx=10, pady=5, fill="x")
        
        self.btn_fill_reagent = ctk.CTkButton(self.frame_right, text=self.LANG[self.current_lang]["op_fill"], command=self.fill_to_reagent, state="disabled", fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.btn_fill_reagent.pack(padx=10, pady=5, fill="x")

        self.btn_modify = ctk.CTkButton(self.frame_right, text=self.LANG[self.current_lang]["op_modify"], command=self.modify_reagent, state="disabled", fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"))
        self.btn_modify.pack(padx=10, pady=5, fill="x")

    def toggle_language(self):
        self.current_lang = "EN" if self.current_lang == "CN" else "CN"
        self.update_ui_text()

    def update_ui_text(self):
        lang = self.LANG[self.current_lang]
        
        self.root.title(lang["title"])
        self.lbl_substrate_title.configure(text=lang["substrate_title"])
        
        self.base_name.configure(placeholder_text=lang["ph_sub_name"])
        self.base_mw.configure(placeholder_text=lang["ph_sub_mw"])
        self.base_mass.configure(placeholder_text=lang["ph_sub_mass"])
        self.base_purity.configure(placeholder_text=lang["ph_sub_purity"])
        
        self.btn_calculate.configure(text=lang["calc_btn"])
        self.btn_lang.configure(text=lang["lang_btn"])
        
        # 更新表头
        self.update_tree_headings()

        self.lbl_add_title.configure(text=lang["add_title"])
        self.reagent_name.configure(placeholder_text=lang["ph_name"])
        self.reagent_mw.configure(placeholder_text=lang["ph_mw"])
        self.reagent_density.configure(placeholder_text=lang["ph_density"])
        self.reagent_purity.configure(placeholder_text=lang["ph_purity"])
        self.reagent_eq.configure(placeholder_text=lang["ph_eq"])
        self.btn_add.configure(text=lang["add_btn"])
        self.btn_copy.configure(text=lang["copy_btn"])
        self.btn_clear.configure(text=lang["clear_btn"])
        if self.lbl_status.cget("text") in ["就绪", "Ready"]:
            self.lbl_status.configure(text=lang["status_ready"])
        
        self.lbl_search_title.configure(text=lang["search_title"])
        self.entry_search.configure(placeholder_text=lang["search_ph"])
        self.btn_search.configure(text=lang["search_btn"])
        
        if self.current_search_result is None:
            self.lbl_res_name.configure(text=lang["res_name"])
            self.lbl_res_mw.configure(text=lang["res_mw"])
            self.lbl_res_density.configure(text=lang["res_density"])
            self.lbl_res_cas.configure(text=lang["res_cas"])
            self.lbl_res_unit.configure(text=lang["res_unit"])
            self.lbl_res_inchikey.configure(text=lang["res_inchikey"])
        
        self.lbl_op_title.configure(text=lang["op_title"])
        self.btn_set_substrate.configure(text=lang["op_set_sub"])
        self.btn_fill_reagent.configure(text=lang["op_fill"])
        self.btn_modify.configure(text=lang["op_modify"])

    def update_tree_headings(self):
        lang = self.LANG[self.current_lang]
        headings = {
            "col_name": lang["col_name"],
            "col_mw": lang["col_mw"],
            "col_density": lang["col_density"],
            "col_purity": lang["col_purity"],
            "col_eq": lang["col_eq"],
            "col_mass": lang["col_mass"],
            "col_vol": lang["col_vol"],
            "col_mmol": lang["col_mmol"]
        }
        for col, text in headings.items():
            self.tree.heading(col, text=text)

    def search_db(self):
        query = self.entry_search.get().strip().lower()
        if not query:
            return
        
        found = None
        # 简单遍历搜索
        for item in self.reagent_db:
            # 匹配 CAS (去空格) 或 Name (模糊)
            if query in item.get('CAS', '').replace(' ', '').lower() or query in item.get('Name', '').lower():
                found = item
                break
        
        if found:
            self.current_search_result = found
            self.lbl_res_name.configure(text=f"名称: {found.get('Name', '-')}")
            self.lbl_res_mw.configure(text=f"MW: {found.get('MW', '-')}")
            self.lbl_res_density.configure(text=f"密度: {found.get('Density', '-')}")
            self.lbl_res_cas.configure(text=f"CAS: {found.get('CAS', '-')}")
            
            # 新增显示
            self.lbl_res_unit.configure(text=f"单位: {found.get('UNIT', '-')}")
            self.lbl_res_inchikey.configure(text=f"InChIKey: {found.get('INCHI_KEY', '-')}")

            self.btn_set_substrate.configure(state="normal")
            self.btn_fill_reagent.configure(state="normal")
            self.btn_modify.configure(state="normal")

            self.display_structure(found.get('SMILES', ''))
            self.lbl_status.configure(text="查询成功", text_color="green")
        else:
            self.current_search_result = None
            self.lbl_res_name.configure(text="名称: 未找到")
            self.lbl_res_mw.configure(text="MW: -")
            self.lbl_res_density.configure(text="密度: -")
            self.lbl_res_cas.configure(text="CAS: -")
            self.lbl_res_unit.configure(text="单位: -")
            self.lbl_res_inchikey.configure(text="InChIKey: -")
            self.lbl_structure.configure(image=None, text="") # 清除图片
            self.structure_ctk_image = None
            
            self.btn_set_substrate.configure(state="disabled")
            self.btn_fill_reagent.configure(state="disabled")
            self.btn_modify.configure(state="disabled")
            self.lbl_status.configure(text="未找到匹配项", text_color="orange")

    def display_structure(self, smiles):
        if not RDKIT_AVAILABLE:
            self.structure_ctk_image = None
            self.lbl_structure.configure(image=None, text="[RDKit未安装]")
            return
            
        if not smiles or smiles == "-":
            self.structure_ctk_image = None
            self.lbl_structure.configure(image=None, text="[无SMILES数据]")
            return

        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol:
                # 绘制到PIL Image
                img = Draw.MolToImage(mol, size=(200, 200))
                # 转换为CTkImage (HighDPI support)
                self.structure_ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=(200, 200))
                self.lbl_structure.configure(image=self.structure_ctk_image, text="")
            else:
                self.structure_ctk_image = None
                self.lbl_structure.configure(image=None, text="[结构解析失败]")
        except Exception as e:
            self.structure_ctk_image = None
            self.lbl_structure.configure(image=None, text=f"[绘制错误: {str(e)}]")

    def modify_reagent(self):
        if not self.current_search_result: return
        
        # 创建弹窗
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("修改化合物信息")
        dialog.geometry("400x500")
        dialog.grab_set() # 模态窗口
        
        # 居中显示
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        data = self.current_search_result
        entries = {}
        
        fields = [
            ("Name", "名称"),
            ("CAS", "CAS号"),
            ("MW", "分子量"),
            ("Density", "密度"),
            ("UNIT", "单位"),
            ("INCHI_KEY", "InChIKey")
        ]
        
        for i, (key, label_text) in enumerate(fields):
            ctk.CTkLabel(dialog, text=label_text).grid(row=i, column=0, padx=20, pady=10, sticky="e")
            entry = ctk.CTkEntry(dialog, width=200)
            entry.grid(row=i, column=1, padx=20, pady=10)
            entry.insert(0, data.get(key, ""))
            entries[key] = entry
            
        def save_changes():
            # 更新内存数据
            new_data = data.copy() # 保持原有其他字段(如SMILES)不变
            for key, entry in entries.items():
                new_data[key] = entry.get().strip()
            
            # 找到并替换
            for idx, item in enumerate(self.reagent_db):
                # 这里假设通过CAS或原始对象引用来定位。
                if item is self.current_search_result:
                    self.reagent_db[idx] = new_data
                    break
            else:
                # 如果没找到引用（不太可能），则按CAS查找
                pass

            # 保存到文件
            self.save_database_to_file()
            
            # 更新当前显示
            self.current_search_result = new_data
            self.lbl_res_name.configure(text=f"名称: {new_data.get('Name', '-')}")
            self.lbl_res_mw.configure(text=f"MW: {new_data.get('MW', '-')}")
            self.lbl_res_density.configure(text=f"密度: {new_data.get('Density', '-')}")
            self.lbl_res_cas.configure(text=f"CAS: {new_data.get('CAS', '-')}")
            self.lbl_res_unit.configure(text=f"单位: {new_data.get('UNIT', '-')}")
            self.lbl_res_inchikey.configure(text=f"InChIKey: {new_data.get('INCHI_KEY', '-')}")
            
            self.lbl_status.configure(text="修改已保存", text_color="green")
            dialog.destroy()

        ctk.CTkButton(dialog, text="保存修改", command=save_changes).grid(row=len(fields), column=0, columnspan=2, pady=20)

    def save_database_to_file(self):
        csv_path = self.db_write_path
        try:
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
            # 获取所有可能的字段名
            fieldnames = set()
            for item in self.reagent_db:
                fieldnames.update(item.keys())
            
            # 确保常用字段在前面
            priority_fields = ['SMILES', 'CAS_ref', 'Name', 'Density', 'UNIT', 'INCHI_KEY', 'CAS', 'MW']
            sorted_fieldnames = [f for f in priority_fields if f in fieldnames] + [f for f in fieldnames if f not in priority_fields]
            
            with open(csv_path, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=sorted_fieldnames)
                writer.writeheader()
                writer.writerows(self.reagent_db)
            self.db_read_path = csv_path
        except Exception as e:
            messagebox.showerror("保存失败", str(e))

    def set_as_substrate(self):
        if not self.current_search_result: return
        
        self.base_name.delete(0, tk.END)
        self.base_name.insert(0, self.current_search_result.get('Name', ''))
        
        self.base_mw.delete(0, tk.END)
        self.base_mw.insert(0, self.current_search_result.get('MW', ''))
        
        self.lbl_status.configure(text="已填充到底物信息", text_color="green")

    def fill_to_reagent(self):
        if not self.current_search_result: return
        
        self.reagent_name.delete(0, tk.END)
        self.reagent_name.insert(0, self.current_search_result.get('Name', ''))
        
        self.reagent_mw.delete(0, tk.END)
        self.reagent_mw.insert(0, self.current_search_result.get('MW', ''))
        
        self.reagent_density.delete(0, tk.END)
        self.reagent_density.insert(0, self.current_search_result.get('Density', ''))
        
        # 聚焦到当量输入框，方便用户输入当量后直接添加
        self.reagent_eq.focus_set()
        self.lbl_status.configure(text="已填充到试剂栏，请输入当量", text_color="green")

    # ---------------------------------------------------------
    # 核心逻辑 (保持数学逻辑不变)
    # ---------------------------------------------------------
    
    def convert_mass_to_g(self, mass, unit):
        if unit == "g": return mass
        elif unit == "mg": return mass / 1000
        elif unit == "kg": return mass * 1000
        return mass

    def get_output_units(self):
        unit_map = {
            "g": ("g", "mL", 1, 1),
            "mg": ("mg", "μL", 1000, 1000),
            "kg": ("kg", "L", 0.001, 0.001)
        }
        return unit_map.get(self.base_mass_unit.get(), ("g", "mL", 1, 1))
    
    def on_unit_change(self, value):
        # 单位改变时自动重算
        self.calculate()

    def add_reagent(self):
        def clean_value(entry, placeholder):
            val = entry.get().strip()
            if not val or val == placeholder: return "-"
            return val

        name = clean_value(self.reagent_name, "")
        mw = clean_value(self.reagent_mw, "")
        density = clean_value(self.reagent_density, "")
        purity = clean_value(self.reagent_purity, "") # 获取含量
        eq = clean_value(self.reagent_eq, "")

        if name == "-" and eq == "-":
            self.lbl_status.configure(text="错误: 请至少输入名称或当量", text_color="red")
            return
        
        if purity == "-" or purity == "":
            purity = "1.0" # 默认为 100% 含量

        # 插入数据，增加 Purity 列
        self.tree.insert("", "end", values=(name, mw, density, purity, eq, "-", "-", "-"))
        
        # 清空并聚焦
        self.reagent_name.delete(0, tk.END)
        self.reagent_mw.delete(0, tk.END)
        self.reagent_density.delete(0, tk.END)
        self.reagent_purity.delete(0, tk.END)
        self.reagent_eq.delete(0, tk.END)
        
        # 自动触发计算
        self.calculate()
        
        # 焦点回到名称框，方便连续输入
        self.reagent_name.focus_set()
        self.lbl_status.configure(text=f"已添加试剂: {name}", text_color="green")

    def set_initial_window_state(self):
        """延迟调用的窗口状态设置函数"""
        try:
            # 优先尝试最大化（Windows）
            self.root.state("zoomed")
        except Exception:
            try:
                # Linux/Mac 或最大化失败时尝试全屏
                self.root.attributes("-fullscreen", True)
            except Exception:
                pass

    def toggle_fullscreen(self, event=None):
        """F11 切换全屏模式"""
        try:
            is_fullscreen = self.root.attributes("-fullscreen")
            self.root.attributes("-fullscreen", not is_fullscreen)
        except Exception:
            pass

    def calculate(self):
        try:
            base_mw_str = self.base_mw.get()
            base_mass_str = self.base_mass.get()
            base_purity_str = self.base_purity.get()
            
            if not base_mw_str or not base_mass_str:
                self.lbl_status.configure(text="提示: 请完善底物信息以进行计算", text_color="orange")
                return

            base_mw = float(base_mw_str)
            base_mass_input = float(base_mass_str)
            
            # 处理底物含量
            try:
                base_purity = float(base_purity_str) if base_purity_str else 1.0
                if base_purity <= 0 or base_purity > 1:
                    base_purity = 1.0 # 异常值默认按1处理
            except ValueError:
                base_purity = 1.0
            
            if base_mw <= 0:
                raise ValueError("分子量必须大于0")
                
            base_mass_g = self.convert_mass_to_g(base_mass_input, self.base_mass_unit.get())
            
            # 核心逻辑：计算底物实际物质的量
            # 实际有效质量 = 投料质量 * 含量
            # mmol = 有效质量 / MW * 1000
            effective_mass_g = base_mass_g * base_purity
            base_mmol = effective_mass_g / base_mw * 1000
            
        except ValueError as e:
            self.lbl_status.configure(text=f"底物输入错误: {str(e)}", text_color="red")
            return

        mass_unit, vol_unit, mass_factor, vol_factor = self.get_output_units()
        
        # 更新每一行
        for iid in self.tree.get_children():
            vals = self.tree.item(iid, "values")
            # vals: name, mw, density, purity, eq, mass_res, vol_res, mmol_res
            # 注意索引变化：purity 是 index 3, eq 是 index 4
            name, mw_str, dens_str, purity_str, eq_str = vals[0], vals[1], vals[2], vals[3], vals[4]
            
            # 尝试获取当量和含量
            try:
                eq = float(eq_str)
            except ValueError:
                # 当量无效则无法计算后续
                self.tree.item(iid, values=(name, mw_str, dens_str, purity_str, eq_str, "-", "-", "-"))
                continue
            
            try:
                purity = float(purity_str)
                if purity <= 0 or purity > 1:
                    purity = 1.0 # 含量异常则按1处理，或者报错
            except ValueError:
                purity = 1.0

            current_mmol = base_mmol * eq
            
            mass_display = "-"
            vol_display = "-"
            
            # 计算质量
            mass_g = None
            if mw_str != "-" and mw_str.strip():
                try:
                    mw = float(mw_str)
                    mass_g = current_mmol * mw / 1000
                    # 考虑含量：实际需要的质量 = 理论质量 / 含量
                    mass_g = mass_g / purity 
                    
                    mass_val = mass_g * mass_factor
                    mass_display = f"{mass_val:.4f} {mass_unit}"
                except ValueError:
                    pass
            
            # 计算体积
            if dens_str != "-" and dens_str.strip() and mass_g is not None:
                try:
                    density = float(dens_str)
                    if density > 0:
                        vol_mL = mass_g / density
                        vol_val = vol_mL * vol_factor
                        vol_display = f"{vol_val:.4f} {vol_unit}"
                except ValueError:
                    pass
            
            self.tree.item(iid, values=(
                name, mw_str, dens_str, purity_str, eq_str,
                mass_display, vol_display, f"{current_mmol:.2f}"
            ))
            
        self.lbl_status.configure(text=f"计算完成。底物: {base_mmol:.2f} mmol", text_color="#2CC985")

    def delete_selected_reagent(self):
        selected = self.tree.selection()
        if not selected: return
        
        if len(selected) > 1 or messagebox.askyesno("确认", "删除选中试剂？"):
            for s in selected:
                self.tree.delete(s)
            self.lbl_status.configure(text="已删除选中项", text_color="gray")

    def modify_selected_reagent(self):
        selected = self.tree.selection()
        if not selected:
            return
        if len(selected) != 1:
            messagebox.showwarning("提示", "一次只能修改一行。")
            return

        iid = selected[0]
        vals = list(self.tree.item(iid, "values"))
        if len(vals) < 8:
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("修改试剂条目")
        dialog.geometry("420x420")
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        fields = [
            ("名称", 0),
            ("分子量", 1),
            ("密度", 2),
            ("含量", 3),
            ("当量", 4),
        ]

        entries = {}
        for i, (label_text, idx) in enumerate(fields):
            ctk.CTkLabel(dialog, text=label_text).grid(row=i, column=0, padx=20, pady=12, sticky="e")
            entry = ctk.CTkEntry(dialog, width=220)
            entry.grid(row=i, column=1, padx=20, pady=12, sticky="w")
            entry.insert(0, "" if vals[idx] == "-" else str(vals[idx]))
            entries[idx] = entry

        def save_changes():
            new_vals = vals[:]
            for idx, entry in entries.items():
                value = entry.get().strip()
                new_vals[idx] = value if value else "-"

            if new_vals[3] == "-" or new_vals[3] == "":
                new_vals[3] = "1.0"

            new_vals[5] = "-"
            new_vals[6] = "-"
            new_vals[7] = "-"

            self.tree.item(iid, values=tuple(new_vals))
            self.calculate()
            self.lbl_status.configure(text=f"已修改试剂: {new_vals[0]}", text_color="green")
            dialog.destroy()

        ctk.CTkButton(dialog, text="保存修改", command=save_changes).grid(row=len(fields), column=0, columnspan=2, pady=25)

    def clear_table(self):
        if not self.tree.get_children(): return
        if messagebox.askyesno("清空", "确定清空所有试剂数据？"):
            for item in self.tree.get_children():
                self.tree.delete(item)
            self.lbl_status.configure(text="表格已清空", text_color="gray")

    def copy_selected_row(self):
        selected = self.tree.selection()
        if not selected: return
        vals = self.tree.item(selected[0], "values")
        self.root.clipboard_clear()
        self.root.clipboard_append("\t".join(vals))
        self.lbl_status.configure(text="已复制该行", text_color="gray")

    def copy_table_to_clipboard(self):
        lines = []
        # 表头
        headers = ["名称", "分子量", "密度", "含量", "当量", "质量", "体积", "mmol"]
        lines.append("\t".join(headers))
        
        # 内容
        for iid in self.tree.get_children():
            vals = self.tree.item(iid, "values")
            lines.append("\t".join(vals))
            
        full_text = "\n".join(lines)
        self.root.clipboard_clear()
        self.root.clipboard_append(full_text)
        self.lbl_status.configure(text="表格内容已复制到剪贴板", text_color="#2CC985")

    def save_selection_to_db(self):
        selected = self.tree.selection()
        if not selected: return
        
        # 只处理第一个选中的
        iid = selected[0]
        vals = self.tree.item(iid, "values")
        # values: Name, MW, Density, ...
        name = vals[0]
        mw = vals[1]
        density = vals[2]
        
        if mw == "-" or density == "-":
            messagebox.showwarning("数据不全", "无法保存：分子量或密度缺失。")
            return

        # 弹窗输入 CAS
        dialog = ctk.CTkInputDialog(text=f"请输入 [{name}] 的 CAS 号:", title="保存到数据库")
        cas = dialog.get_input()
        
        if not cas:
            return # 用户取消或未输入
            
        cas = cas.strip()
        
        # 检查数据库
        if self.check_cas_exists(cas):
            messagebox.showerror("重复", f"CAS 号 {cas} 已存在于数据库中。")
            return
            
        # 写入
        try:
            new_item = {
                "SMILES": "-",
                "CAS_ref": cas,
                "Name": name,
                "Density": density,
                "UNIT": "g/cm3",
                "INCHI_KEY": "-",
                "CAS": cas,
                "MW": mw,
            }
            self.reagent_db.append(new_item)
            self.save_database_to_file()
            
            # 重新加载内存中的数据库
            self.load_database()
            self.lbl_status.configure(text=f"已保存 {name} 到数据库", text_color="green")
        except Exception as e:
            messagebox.showerror("错误", f"写入失败: {e}")

    def check_cas_exists(self, cas):
        for item in self.reagent_db:
            if item.get('CAS') == cas or item.get('CAS_ref') == cas:
                return True
        return False

if __name__ == "__main__":
    root = ctk.CTk()
    app = RMCApp(root)
    root.mainloop()
