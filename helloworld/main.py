import os
os.environ['KIVY_GL_BACKEND'] = 'angle_sdl2'

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.core.text import LabelBase
from kivy.resources import resource_find
from kivy.graphics import Color, Rectangle
from kivy.core.window import Window

# ===== 中文字体注册（比 resource_find 可靠）=====
FONT = r'C:\Windows\Fonts\msyh.ttc'
if os.path.exists(FONT):
    LabelBase.register(name='MSYH', fn_regular=FONT)
    FONT_NAME = 'MSYH'
else:
    FONT_NAME = 'Roboto'   # 找不到就用默认字体

# ===== 遥控器按键映射（上键坏了，用 0 代替）=====
KEY_LEFT = 276
KEY_RIGHT = 275
KEY_DOWN = 274
KEY_UP = 273
KEY_0_MAIN = 48      # 主键盘 0
KEY_0_NUMPAD = 282   # 小键盘 0
KEY_OK = 13          # 回车 / 遥控器中间圆键


class FocusButton(Button):
    """带焦点指示器的按钮：被选中时右上角显示一个小正方形"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.is_focus = False
        self.row = 0
        self.col = 0
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def _redraw(self, *args):
        # 每次先清空，再按需画，保证只有一个方块
        self.canvas.after.clear()
        if self.is_focus:
            with self.canvas.after:
                Color(1, 0.2, 0.2, 1)
                Rectangle(size=(18, 18),
                          pos=(self.x + self.width - 22,
                               self.y + self.height - 22))

    def set_focus(self, state):
        self.is_focus = state
        self._redraw()


class MainApp(App):
    def build(self):
        root = BoxLayout(orientation='vertical', padding=5, spacing=5)

        # ===== 界面：行数、列数按实际布局改 =====
        ROWS, COLS = 1, 1
        self.grid = []
        for row in range(ROWS):
            line = []
            for col in range(COLS):
                btn = FocusButton(
                    text=f'111.mp4',
                    font_name=FONT_NAME,
                    font_size=30
                )
                btn.row, btn.col = row, col
                btn.bind(on_press=self.on_click)
                root.add_widget(btn)
                line.append(btn)
            self.grid.append(line)

        # 初始焦点：左上角
        self.cur_row, self.cur_col = 0, 0
        self.grid[0][0].set_focus(True)

        # 接收遥控器 / 键盘按键
        Window.bind(on_key_down=self.on_key_down)

        return root

    # ===== 按键处理 =====
    def on_key_down(self, window, keycode, text, modifiers):
        if keycode == KEY_LEFT:
            self.move(-1, 0)
        elif keycode == KEY_RIGHT:
            self.move(1, 0)
        elif keycode == KEY_DOWN:
            self.move(0, 1)
        elif keycode in (KEY_UP, KEY_0_MAIN, KEY_0_NUMPAD):
            self.move(0, -1)          # 0 键代替坏掉的上键
        elif keycode == KEY_OK:
            self.do_confirm()
        return True

    # ===== 焦点移动：判断那个方向有没有组件 =====
    def move(self, dx, dy):
        nr = self.cur_row + dy
        nc = self.cur_col + dx
        if 0 <= nr < len(self.grid) and 0 <= nc < len(self.grid[0]):
            self.grid[self.cur_row][self.cur_col].set_focus(False)  # 删旧方块
            self.cur_row, self.cur_col = nr, nc
            self.grid[nr][nc].set_focus(True)                        # 画新方块

    # ===== 确认键：先判断是哪个组件，再打开文件 =====
    def do_confirm(self):
        btn = self.grid[self.cur_row][self.cur_col]
        self.open_file(btn)

    def on_click(self, btn):
        self.cur_row, self.cur_col = btn.row, btn.col
        self.open_file(btn)

    def open_file(self, btn):
        wjj = btn.text  # 获取按钮上写的文件名，比如 111.mp4

        # 1. 定义安卓系统常见的U盘挂载根目录
        possible_roots = ['/storage', '/mnt/media_rw']
        usb_base_path = None

        # 2. 动态遍历，寻找真实的U盘路径
        for root in possible_roots:
            if os.path.exists(root):
                # 列出该目录下的所有文件夹
                for folder in os.listdir(root):
                    folder_path = os.path.join(root, folder)
                    # 排除安卓自带的内部存储文件夹，剩下的通常就是U盘了
                    if os.path.isdir(folder_path) and folder not in ['emulated', 'self', '0']:
                        usb_base_path = folder_path
                        break
            if usb_base_path:
                break

        # 3. 拼接最终的文件路径并打开
        if usb_base_path:
            ss = os.path.join(usb_base_path, wjj)
            if os.path.exists(ss):
                # 注意：os.startfile 只能在 Windows 用，安卓上必须用下面这行
                from kivy.utils import platform
                if platform == 'android':
                    from android.storage import primary_external_storage_path
                    # 在安卓上调用系统播放器打开视频
                    from jnius import autoclass
                    Intent = autoclass('android.content.Intent')
                    Uri = autoclass('android.net.Uri')
                    File = autoclass('java.io.File')

                    intent = Intent(Intent.ACTION_VIEW)
                    file = File(ss)
                    intent.setDataAndType(Uri.fromFile(file), "video/*")
                    autoclass('org.kivy.android.PythonActivity').mActivity.startActivity(intent)
                else:
                    os.startfile(ss)  # 兼容在电脑上测试
            else:
                print('文件不存在: ' + ss)
        else:
            print('未检测到U盘！')

if __name__ == '__main__':
    MainApp().run()
