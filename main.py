"""
网易云音乐解析器 - Kivy App
从链接提取歌曲ID，获取播放地址
"""
import requests
import re
from kivy.config import Config
Config.set('kivy', 'log_level', 'warning')
Config.set('kivy', 'exit_on_escape', '1')

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.clipboard import Clipboard
from kivy.clock import Clock
from kivy.utils import platform


class ParserApp(App):
    def build(self):
        self.title = '网易云音乐解析器'
        self.root = BoxLayout(orientation='vertical', padding=20, spacing=12)

        # Logo / title
        title = Label(
            text='[b]♪ 网易云音乐解析器[/b]',
            markup=True,
            size_hint_y=0.08,
            font_size='18sp',
            color=(0.9, 0.2, 0.2, 1)
        )
        self.root.add_widget(title)

        # Input area
        self.input = TextInput(
            hint_text='请输入网易云链接或歌曲ID',
            multiline=False,
            size_hint_y=0.1,
            font_size='16sp',
            padding=(12, 10),
            background_normal='',
            background_color=(1, 1, 1, 1),
            foreground_color=(0.1, 0.1, 0.1, 1),
            cursor_color=(0.9, 0.2, 0.2, 1),
            border=(2, 2, 2, 2)
        )
        self.input.bind(on_text_validate=self.parse)
        self.root.add_widget(self.input)

        # Buttons
        btn_layout = BoxLayout(size_hint_y=0.1, spacing=10)
        self.parse_btn = Button(
            text='🔍 解析',
            font_size='16sp',
            background_color=(0.9, 0.2, 0.2, 1),
            background_normal='',
            color=(1, 1, 1, 1),
            bold=True
        )
        self.parse_btn.bind(on_press=self.parse)
        clear_btn = Button(
            text='清空',
            font_size='16sp',
            background_color=(0.5, 0.5, 0.5, 1),
            background_normal='',
            color=(1, 1, 1, 1)
        )
        clear_btn.bind(on_press=self.clear_all)
        btn_layout.add_widget(self.parse_btn)
        btn_layout.add_widget(clear_btn)
        self.root.add_widget(btn_layout)

        # Status
        self.status = Label(
            text='就绪',
            size_hint_y=0.06,
            font_size='13sp',
            color=(0.5, 0.5, 0.5, 1)
        )
        self.root.add_widget(self.status)

        # Result area (scrollable)
        self.result_box = BoxLayout(orientation='vertical', size_hint_y=0.6, spacing=6)

        scroll = ScrollView(size_hint=(1, 0.55))
        self.info_label = Label(
            text='',
            markup=True,
            size_hint_y=None,
            font_size='14sp',
            color=(0.1, 0.1, 0.1, 1),
            padding=(10, 10),
            text_size=(self.root.width * 0.85, None),
            halign='center'
        )
        self.info_label.bind(texture_size=lambda *x: setattr(self.info_label, 'height', self.info_label.texture_size[1]))
        scroll.add_widget(self.info_label)
        self.root.add_widget(scroll)

        # Copy button
        self.copy_btn = Button(
            text='📋 复制链接',
            size_hint_y=0.1,
            font_size='16sp',
            background_color=(0.2, 0.5, 0.9, 1),
            background_normal='',
            color=(1, 1, 1, 1),
            disabled=True
        )
        self.copy_btn.bind(on_press=self.copy_to_clipboard)
        self.root.add_widget(self.copy_btn)

        self.current_url = ''
        return self.root

    def get_song_id(self, text):
        text = text.strip()
        if text.isdigit():
            return text
        m = re.search(r'[?&]id=(\d+)', text)
        if m:
            return m.group(1)
        m = re.search(r'/(\d{4,})\?', text)
        if m:
            return m.group(1)
        m = re.search(r'/(\d{4,})(?:/|$)', text)
        if m:
            return m.group(1)
        return None

    def parse(self, *args):
        text = self.input.text.strip()
        if not text:
            self.show_status('请输入链接或歌曲ID', (0.9, 0.2, 0.2, 1))
            return

        song_id = self.get_song_id(text)
        if not song_id:
            self.show_status('无法识别的链接格式', (0.9, 0.2, 0.2, 1))
            return

        self.show_status('正在解析...', (0.2, 0.5, 0.8, 1))
        self.parse_btn.disabled = True
        Clock.schedule_once(lambda dt: self.do_parse(song_id), 0.1)

    def do_parse(self, song_id):
        try:
            # Method 1: Try third-party API
            try:
                r = requests.get(
                    'https://api.qijieya.cn/meting/?type=url&id=' + song_id,
                    timeout=5
                )
                url = r.text.strip()
                if url and url.startswith('http'):
                    self.show_result(song_id, url, 'API')
                    return
            except Exception:
                pass

            # Method 2: Use official outer URL
            url = 'https://music.163.com/song/media/outer/url?id=' + song_id + '.mp3'

            # Try to get song info
            try:
                r2 = requests.get(
                    'https://music.163.com/api/song/detail?id=' + song_id + '&ids=%5B' + song_id + '%5D',
                    headers={
                        'User-Agent': 'Mozilla/5.0',
                        'Referer': 'https://music.163.com/'
                    },
                    timeout=5
                )
                j = r2.json()
                song = j.get('songs', [{}])[0]
                name = song.get('name', '未知歌曲')
                artists = '/'.join([a.get('name', '') for a in song.get('artists', [])]) or '未知歌手'
                album = song.get('album', {}).get('name', '')
                info = f'[b]{name}[/b]\n{artists}'
                if album:
                    info += f'\n专辑: {album}'
                self.show_result(song_id, url, '网易云官方', info)
            except Exception:
                self.show_result(song_id, url, '网易云官方')

        except Exception as e:
            self.show_status('解析失败: ' + str(e), (0.9, 0.2, 0.2, 1))
            self.parse_btn.disabled = False

    def show_result(self, song_id, url, source, extra_info=None):
        info = extra_info or f'歌曲ID: {song_id}'
        info += f'\n\n[size=12sp]来源: {source}[/size]'
        info += f'\n\n[size=12sp][color=3388ff]{url}[/color][/size]'
        self.info_label.text = info
        self.current_url = url
        self.copy_btn.disabled = False
        self.parse_btn.disabled = False
        self.show_status('解析成功 ✓', (0.1, 0.7, 0.2, 1))

    def copy_to_clipboard(self, *args):
        if self.current_url:
            Clipboard.copy(self.current_url)
            self.show_status('已复制到剪贴板 ✓', (0.1, 0.7, 0.2, 1))

    def clear_all(self, *args):
        self.input.text = ''
        self.info_label.text = ''
        self.current_url = ''
        self.copy_btn.disabled = True
        self.show_status('已清空', (0.5, 0.5, 0.5, 1))

    def show_status(self, text, color=None):
        if color:
            self.status.color = color
        self.status.text = text


if __name__ == '__main__':
    ParserApp().run()
