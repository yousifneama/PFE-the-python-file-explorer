import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QFrame, QLabel, QVBoxLayout, QWidget, QGridLayout, QFileIconProvider, QScrollArea, QInputDialog,QLineEdit
from PyQt5.QtGui import QIcon, QFont, QFontMetrics
from PyQt5.QtCore import Qt, QFileInfo
import subprocess
import ctypes
import os
ctypes.WinDLL(os.path.join(os.getcwd(),r"everything\dll\Everything64.dll"))
# Load the Everything DLL
dll_path = os.path.join(os.getcwd(),r"everything\dll\Everything64.dll")  # change this to your real path
everything = ctypes.WinDLL(dll_path)
# Define function prototypes
everything.Everything_SetSearchW.argtypes = [ctypes.c_wchar_p]
everything.Everything_QueryW.argtypes = [ctypes.c_bool]
everything.Everything_GetNumResults.restype = ctypes.c_uint
everything.Everything_GetResultFullPathNameW.argtypes = [ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_uint]
item_matrix = {}
keyboard_scroll = 0
def search_everything(query,current_path):
    if current_path:
        # Combine the folder_path and query for Everything search syntax
        # Example: C:\Users\Me\Documents\ *.pdf
        search_query = f'"{current_path}\\{query}"'
    else:
        search_query = query
    everything.Everything_SetSearchW(query)
    if not everything.Everything_QueryW(True):
        raise Exception("Everything query failed")
    num_results = everything.Everything_GetNumResults()
    results = []
    
    for i in range(num_results):
        buf = ctypes.create_unicode_buffer(260)  # MAX_PATH length
        everything.Everything_GetResultFullPathNameW(i, buf, 260)
        results.append(buf.value)
    
    return results










# Current globals
shift_pressed = False
ctrl_pressed = False
current_selection = None
current_selection_index = None
history_pointer = 0
selected_items = []
current_path = "c:/"
history = [current_path]
#shorcuts
append_dir_keys = [Qt.Key_Return, Qt.Key_Insert]
go_prev_keys = [Qt.Key_Home]
go_next_keys = [Qt.Key_End]

go_pardir_keys = [Qt.Key_Backspace]
nav_keys = ["W", "S", "A", "D"]
open_url_input_dialog_keys = [Qt.Key_O]
search_keys = [Qt.Key_F3, Qt.Key_PageUp, Qt.Key_F]













def visit(path):
    global history
    global history_pointer
        # When navigating to a new path, discard "forward" history
    if history_pointer < len(history) - 1:
        history = history[:history_pointer + 1]
    history.append(path)
    history_pointer += 1

def can_go_back():
    global history_pointer
    return history_pointer > 0

def can_go_forward():
    global history_pointer
    return history_pointer < len(history) - 1

def go_back():
    global history
    global history_pointer
    if can_go_back():
        history_pointer -= 1
        return history[history_pointer]
    return None

def go_forward():
    global history
    global history_pointer
    if can_go_forward():
        history_pointer += 1
        return history[history_pointer]
    return None













def open_file(path):
    if sys.platform.startswith("win"):
        try:
            os.startfile(path)  # Works if a default app is set
            #os.startfile(path)  # Works if a default app is set
        except OSError:
            subprocess.run(["rundll32.exe", "shell32.dll,OpenAs_RunDLL", path])  # Forces "Open With" dialog
    elif sys.platform.startswith("darwin"):
        subprocess.Popen(["open", path])  # macOS
    else:
        subprocess.Popen(["xdg-open", path])  # Linux

def append_dir(path: str, file_type):
    global history
    global history_pointer
    global current_path
    if file_type == "folder":
        current_path = path
        window.redraw(current_path)
        visit(current_path)
    else:
        open_file(path)

class HoverFrame(QFrame):
    def __init__(self, file_name, file_full_path, file_extension, file_type, pos):
        self.is_selected = False
        self.file_name = file_name
        self.file_full_path = file_full_path
        self.file_extension = file_extension
        self.file_type = file_type
        self.pos = pos
        super().__init__()

        self.setProperty("selected", False)
        self.setProperty("hover", False)
        self.updateStyle()






    def enterEvent(self, event):
        self.setProperty("hover", True)
        self.updateStyle()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setProperty("hover", False)
        self.updateStyle()
        super().leaveEvent(event)

    def updateStyle(self):
        self.setStyleSheet("""
            QFrame[hover="false"] {
                border: 2px solid #1e1e1e;
            }
            QFrame[hover="true"] {
                border: 2px solid #e2c4ea;
            }
            QFrame[selected="false"] {
                background-color:#1e1e1e;
            }
            QFrame[selected="true"] {
                background-color:#e2c4ea;
            }
            QFrame[selected="true"] QLabel {
                background-color: #e2c4ea;
                color: #1e1e1e;
            }
        """)

    
    def unselect(self):
        global selected_items
        if self in selected_items:  # <-- check first
            selected_items.remove(self)
        self.is_selected = False
        self.setProperty("selected", False)
        self.updateStyle()
    










    def unselect_all(self):
        global selected_items
        if selected_items:
            for item in selected_items.copy():  # <--- COPY
                item.unselect()
            selected_items.clear()  # <--- clear the list safely afterward

    






    def compute_max_columns(self):
        return max(col for (row, col) in item_matrix.keys()) + 1


    def selectfromto(self, select_to):
        global selected_items
        if not selected_items:
            return  # nothing selected yet
        current_selected = selected_items[0]
        max_columns = self.compute_max_columns()
        start_row, start_col = current_selected.pos
        end_row, end_col = select_to

        if start_row > end_row:
            start_row, end_row = end_row, start_row
            start_col, end_col = end_col, start_col
        
        selected_items = []
        for row in range(start_row, end_row + 1):
            if row == start_row:
                col_start = start_col
                col_end = max_columns - 1 if row != end_row else end_col
            elif row == end_row:
                col_start = 0
                col_end = end_col
            else:
                col_start = 0
                col_end = max_columns - 1

            for col in range(col_start, col_end + 1):
                item = item_matrix.get((row, col))
                if item:
                    if item not in selected_items:
                        selected_items.append(item)
        self.aplly_selection()                
        






    def aplly_selection(self):
        global selected_items
        
        # Avoid accessing deleted objects
        valid_items = [item for item in selected_items if item is not None]
        
        for item in item_matrix:
            item_v = item_matrix.get(item)
            if item_v:
                item_v.setProperty("selected", False)
                item_v.updateStyle()

        for item in valid_items:
            if item is not None:
                item.setProperty("selected", True)
                item.updateStyle()




    def mousePressEvent(self, event):
        global ctrl_pressed
        global shift_pressed
        global selected_items
        global current_selection
        global current_selection_index
        if ctrl_pressed:
            if self.is_selected:
                self.unselect()
                

            else:
                
                selected_items.append(self)
                self.aplly_selection()
        elif shift_pressed:
            select_to = self.pos
            self.selectfromto(select_to)



        else:
            selected_items = []
            selected_items.append(self)
            self.aplly_selection()
            current_selection = selected_items[0]
            current_selection_index = current_selection.pos
 

        
        super().mousePressEvent(event)
  

    def mouseDoubleClickEvent(self, event):
        global selected_items
        append_dir(self.file_full_path, self.file_type)
        selected_items = []
        super().mouseDoubleClickEvent(event)
        selected_items = []

class MyWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
    def initUI(self):
        
        self.setGeometry(100, 100, 800, 600)
        self.setWindowTitle('Hover Frame Example')

        self.text_color = "white"
        self.window_color = "#1e1e1e"
        self.setStyleSheet(f"background-color: {self.window_color};color: {self.text_color};")

        self.item_width = 150  # Item size
        self.item_spacing = 5  # Space between items

        self.icon_provider = QFileIconProvider()  # Initialize icon provider

        screen_geometry = QApplication.primaryScreen().geometry()
        self.screen_width = screen_geometry.width()
        self.screen_height = screen_geometry.height()

        self.max_items_per_column = (self.screen_width + self.item_spacing) // (self.item_width + self.item_spacing)
        self.max_items_per_row = (self.screen_height + self.item_spacing) // (self.item_width + self.item_spacing)
        
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)

        # Create a QVBoxLayout for the central widget
        self.central_layout = QVBoxLayout(self.central_widget)

        # Create a scroll area to hold the grid layout
        self.scroll_area = QScrollArea(self.central_widget)
        self.scroll_area.setWidgetResizable(True)

        # Create a widget to contain the grid layout
        self.scroll_content = QWidget()
        self.scroll_area.setWidget(self.scroll_content)

        # Add the scroll area to the central layout
        self.central_layout.addWidget(self.scroll_area)

        # Create the grid layout
        # Create a frame for the text bar
        self.text_bar_frame = QFrame(self.central_widget)
        self.text_bar_frame.setFrameShape(QFrame.StyledPanel)
        self.text_bar_frame.setFixedHeight(50)
        self.text_bar_frame.setStyleSheet(f"background-color: {self.window_color};")

        # Create a layout for the text bar frame
        self.text_bar_layout = QVBoxLayout(self.text_bar_frame)
        self.text_bar_layout.setContentsMargins(10, 10, 10, 10)

        # Create a QLabel for the text bar
        self.text_bar_label = QLineEdit(current_path, self.text_bar_frame)
        self.text_bar_label.setStyleSheet(f"color: {self.text_color}; font-size: 16px; border: none; background: transparent;")

        self.text_bar_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        # Add the label to the text bar layout
        self.text_bar_layout.addWidget(self.text_bar_label)
        self.text_bar_label.returnPressed.connect(self.on_path_entered)
        # Add the text bar frame to the central layout
        self.central_layout.addWidget(self.text_bar_frame)
        self.grid_layout = QGridLayout(self.scroll_content)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.grid_layout.setSpacing(self.item_spacing)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
    
    
    def on_path_entered(self):
        self.navigate_to_url(self.text_bar_label.text())
    
    def go_prev(self):
        global current_selection_index
        global current_selection
        global current_path
        global selected_items
        old_dir = (current_path)
        back_value = go_back()
        if back_value:        
            current_path = back_value 
            self.redraw(current_path)

            for item in item_matrix:
                item_v = item_matrix[item]

                
                if item_v.file_full_path == old_dir:
                    selected_items.append(item_v)
                    current_selection = item_v
                    current_selection_index = current_selection.pos
                    item_v.aplly_selection()








    
    def go_next(self):
        global current_path
        next_value = go_forward()
        if next_value:        
            current_path = next_value 
            self.redraw(current_path)
        
        
        
        #
        # current_path = history[history_pointer]
        #history_pointer-=1
        #if history_pointer > len(history):



    def go_pardir(self):
        global current_selection_index
        global current_selection
        global selected_items
        global current_path
        old_dir = os.path.normpath(current_path)
        pardir = os.path.abspath(os.path.join(current_path, os.pardir))
        current_path = pardir
        self.redraw(current_path)
        for item in item_matrix:
            item_v = item_matrix[item]

            if item_v.file_full_path == old_dir:
                selected_items.append(item_v)
                current_selection = item_v
                current_selection_index = current_selection.pos
                item_v.aplly_selection()

    def nav(self, direction):
        global current_selection
        global current_selection_index
        if current_selection is None:
            current_selection_index = (0, 0)
            
            selected_items.append(item_matrix[0, 0])

            item_matrix[0, 0].aplly_selection()
            
            
            
            #AttributeError: 'QScrollArea' object has no attribute 'verticalScrollBar'. Did you mean: 'verticalScrollBar'?






            current_selection = item_matrix[0, 0]
        else:
            

            if direction == "up":
                new_index = (current_selection_index[0] - 1, current_selection_index[1])
                if current_selection_index[0]<4:
                    self.scroll_area.verticalScrollBar().setValue(self.scroll_area.verticalScrollBar().value() - self.item_width + self.item_spacing)
            
            
            
            
            
            
            
            elif direction == "down":
                new_index = (current_selection_index[0] + 1, current_selection_index[1])
                if current_selection_index[0]>4:
                    self.scroll_area.verticalScrollBar().setValue(self.scroll_area.verticalScrollBar().value() + self.item_width + self.item_spacing)
            
            elif direction == "left":
                new_index = (current_selection_index[0], current_selection_index[1] - 1)
            elif direction == "right":
                new_index = (current_selection_index[0], current_selection_index[1] + 1)
            else:
                return

            if new_index in item_matrix:
                if shift_pressed == False and ctrl_pressed == False:
                    for item in item_matrix:
                        item = item_matrix[item]
                        item.is_selected = False
                        item.setProperty("selected", False)
                        item.updateStyle()
                        if item in selected_items:
                            selected_items.remove(item)
                

                
                selected_items.append(item_matrix[new_index])
                current_selection = item_matrix[new_index]

                current_selection.aplly_selection()
                
                
            




                current_selection_index = new_index
    def keyPressEvent(self, event):
        global shift_pressed
        global ctrl_pressed
        shift_id = Qt.Key_Shift
        ctrl_id = Qt.Key_Control
        back_space_id = Qt.Key_Backspace   # Backspace key code
        ctrl_u_id = Qt.Key_U    # Ctrl+U key code
        arrow_up_id = Qt.Key_W
        arrow_down_id = Qt.Key_S  # Arrow up key code
        arrow_left_id = Qt.Key_A  # Arrow up key code
        arrow_right_id = Qt.Key_D  # Arrow up key code
          # Arrow up key code

        if event.key() == shift_id:
            shift_pressed = True
        if event.key() == ctrl_id:
            ctrl_pressed = True

        if event.key() == arrow_up_id:
            self.nav("up")
        if event.key() == arrow_down_id:
            self.nav("down")
        if event.key() == arrow_left_id:
            self.nav("left")
        if event.key() == arrow_right_id:
            self.nav("right")

        if event.key() in go_prev_keys:
            self.go_prev()
        
        if event.key() in go_next_keys:
            self.go_next()
        
        if event.key() == Qt.Key_PageUp:
            print("fewsf")
        


        if event.key() in go_pardir_keys:
            self.go_pardir()
        
        if event.key() in open_url_input_dialog_keys:
            self.open_url_input_dialog()

        if event.key() in search_keys:

            self.open_search_dialog()
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        global shift_pressed
        global ctrl_pressed
        ctrl_id = Qt.Key_Control
        shift_id = Qt.Key_Shift

        if event.key() in append_dir_keys:
            if current_selection is not None:
                append_dir(current_selection.file_full_path, current_selection.file_type)
        
        
        if event.key() == shift_id:
            shift_pressed = False

        if event.key() == ctrl_id:
            ctrl_pressed = False

        super().keyReleaseEvent(event)


    def search(self, query):
        global selected_items
        global item_matrix
        results = search_everything(query,current_path)
        if len(results) == 0:
            print("No results found.")
            return




        for item in item_matrix:
            self.grid_layout.removeWidget(item_matrix[item])
            item_matrix[item].deleteLater()        
        selected_items = []
        item_matrix = {}

        files = results
        row, column = 0, 0

        for file in files:
            file_full_path = file
            file_name = os.path.basename(file)
            _, file_extension = os.path.splitext(file)
            if os.path.isdir(file_full_path):
                file_type = "folder"
            else:
                file_type = "file"

            frame = HoverFrame(file_name=file_name, file_full_path=file_full_path, file_extension=file_extension, file_type=file_type, pos=(row, column))
            frame.setFrameShape(QFrame.StyledPanel)
            frame.setFixedSize(self.item_width, self.item_width)

            layout = QVBoxLayout(frame)
            layout.setAlignment(Qt.AlignCenter)
            icon_size = self.item_width - 50  # Define the icon size based on the item width (with padding)
            icon_label = QLabel()
            file_info = QFileInfo(file_full_path)
            file_icon = self.icon_provider.icon(file_info)
            
            if file_icon.isNull():
              # If icon not found, manually assign an icon (for EXE, etc.)
                file_icon = QIcon(r"3d.svg")  # You can set your default icon path here
            icon_label.setPixmap(file_icon.pixmap(icon_size, icon_size).scaled(icon_size, icon_size, Qt.KeepAspectRatio))  # Maintain aspect ratio

            text_label = QLabel(file_name)
            text_label.setAlignment(Qt.AlignCenter)
            text_label.setStyleSheet(f"color: {self.text_color};")

            font_metrics = QFontMetrics(text_label.font())
            elided_text = font_metrics.elidedText(file_name, Qt.ElideRight, 100)
            text_label.setText(elided_text)

            layout.addWidget(icon_label)
            layout.addWidget(text_label)

            item_matrix[row, column] = frame

            column += 1
            if column >= self.max_items_per_column:
                column = 0
                row += 1



        self.show_on_window()











    def open_search_dialog(self):
        # Open input dialog to get the URL
        
        url, ok = QInputDialog.getText(self, "Enter Search Query", "Please enter the Search Query:",)
        
        if ok and url:
            self.search(url)







    def open_url_input_dialog(self):
        # Open input dialog to get the URL
        
        url, ok = QInputDialog.getText(self, "Enter URL", "Please enter the URL:",)
        
        if ok and url:
            self.navigate_to_url(url)

    def navigate_to_url(self, url):
        global current_path
        if os.path.isdir(url):
            current_path = url
            self.redraw(current_path)
            visit(current_path)
        elif os.path.isfile(url):
            open_file(url)
        else:
            print(f"Path does not exist: {url}")

    def redraw(self, path):
        global item_matrix
        global current_path
        global selected_items 
        global current_selection
        selected_items = []
        current_selection = None
        for item in item_matrix:
            self.grid_layout.removeWidget(item_matrix[item])
            item_matrix[item].deleteLater()        
        item_matrix = {}
        files = os.listdir(path)
        row, column = 0, 0

        for file in files:
            file_full_path = os.path.join(path, file)
            file_name, file_extension = os.path.splitext(file)
            if os.path.isdir(file_full_path):
                file_type = "folder"
            else:
                file_type = "file"

            frame = HoverFrame(file_name=file, file_full_path=file_full_path, file_extension=file_extension, file_type=file_type, pos=(row, column))
            frame.setFrameShape(QFrame.StyledPanel)
            frame.setFixedSize(self.item_width, self.item_width)

            layout = QVBoxLayout(frame)
            layout.setAlignment(Qt.AlignCenter)
            icon_size = self.item_width - 50  # Define the icon size based on the item width (with padding)
            icon_label = QLabel()
            file_info = QFileInfo(file_full_path)
            file_icon = self.icon_provider.icon(file_info)
            
            if file_icon.isNull():
              # If icon not found, manually assign an icon (for EXE, etc.)
                file_icon = QIcon(r"3d.svg")  # You can set your default icon path here
            icon_label.setPixmap(file_icon.pixmap(icon_size, icon_size).scaled(icon_size, icon_size, Qt.KeepAspectRatio))  # Maintain aspect ratio

            text_label = QLabel(file)
            text_label.setAlignment(Qt.AlignCenter)
            text_label.setStyleSheet(f"color: {self.text_color};")

            font_metrics = QFontMetrics(text_label.font())
            elided_text = font_metrics.elidedText(file, Qt.ElideRight, 100)
            text_label.setText(elided_text)

            layout.addWidget(icon_label)
            layout.addWidget(text_label)

            item_matrix[row, column] = frame

            column += 1
            if column >= self.max_items_per_column:
                column = 0
                row += 1
        self.text_bar_label.setText(current_path)
        self.show_on_window()

    def show_on_window(self):
        global selected_items
        for item in item_matrix:
            if item[1] <= self.max_items_per_column and item[0] <= self.max_items_per_row:
                self.grid_layout.addWidget(item_matrix[item], item[0], item[1])
        selected_items = []

if __name__ == "__main__":#
    app = QApplication(sys.argv)
    font = QFont()
    font.setPointSize(12)
    app.setFont(font)

    window = MyWindow()
    window.redraw(current_path)
    
    window.showFullScreen()
    sys.exit(app.exec_())
