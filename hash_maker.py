import sys
from PyQt5.QtWidgets import QApplication, QListView, QStyledItemDelegate, QWidget, QVBoxLayout, QLabel, QFileIconProvider, QFrame
from PyQt5.QtGui import QPixmap, QIcon, QFontMetrics, QColor
from PyQt5.QtCore import Qt, QSize, QAbstractListModel, QModelIndex, QVariant, QFileInfo


class ItemData:
    def __init__(self, file_name, file_full_path, file_extension, file_type, pos):
        self.file_name = file_name
        self.file_full_path = file_full_path
        self.file_extension = file_extension
        self.file_type = file_type
        self.pos = pos
        self.is_selected = False
        self.is_hovered = False

    def paint(self, painter, option):
        icon_size = 50  # Adjust icon size as needed

        # Use QFileIconProvider to get the icon
        icon_provider = QFileIconProvider()
        file_info = QFileInfo(self.file_full_path)
        file_icon = icon_provider.icon(file_info)

        if file_icon.isNull():
            file_icon = QIcon("3d.svg")  # Use a default icon if not found

        pixmap = file_icon.pixmap(icon_size, icon_size).scaled(icon_size, icon_size, Qt.KeepAspectRatio)
        painter.drawPixmap(option.rect.topLeft(), pixmap)

        # Draw the file name (elided if too long)
        text_label = QLabel(self.file_name)
        font_metrics = QFontMetrics(text_label.font())
        elided_text = font_metrics.elidedText(self.file_name, Qt.ElideRight, 100)

        text_rect = option.rect.adjusted(0, icon_size + 10, 0, 0)
        painter.drawText(text_rect, Qt.AlignCenter, elided_text)

        # Styling for hover and selection
        if self.is_selected:
            painter.setPen(QColor("#e2c4ea"))
            painter.setBrush(QColor("#e2c4ea"))
            painter.drawRect(option.rect)

        if self.is_hovered:
            painter.setPen(QColor("#a2a2a2"))
            painter.setBrush(QColor("#a2a2a2"))
            painter.drawRect(option.rect)


class LazyListModel(QAbstractListModel):
    def __init__(self, items):
        super().__init__()
        self._items = items

    def rowCount(self, parent=QModelIndex()):
        return len(self._items)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return QVariant()
        item = self._items[index.row()]
        if role == Qt.DisplayRole:
            return item.file_name
        elif role == Qt.UserRole:
            return item
        return QVariant()


class ItemDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        item_data = index.data(Qt.UserRole)
        item_data.paint(painter, option)

    def sizeHint(self, option, index):
        return QSize(150, 150)  # Adjust item size


class MyWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Sample data for 10,000 items (you should replace this with real data)
        self.items = [
            ItemData(f"Item {i}", f"file_{i}", f"/path/to/file_{i}.txt", ".txt", (i // 5, i % 5))
            for i in range(10000)
        ]

        # Set up the model and delegate
        self.model = LazyListModel(self.items)
        self.delegate = ItemDelegate()

        # Set up the view
        self.list_view = QListView()
        self.list_view.setViewMode(QListView.IconMode)
        self.list_view.setResizeMode(QListView.Adjust)
        self.list_view.setMovement(QListView.Static)
        self.list_view.setSpacing(5)
        self.list_view.setWrapping(True)
        self.list_view.setSelectionMode(QListView.SingleSelection)
        self.list_view.setModel(self.model)
        self.list_view.setItemDelegate(self.delegate)

        # Custom stylesheet for styling the frame, items, and selection/hover effects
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
            QListView {
                background-color: #2e2e2e;
                border: 1px solid #444444;
                padding: 10px;
                border-radius: 10px;
            }
            QListView::item {
                background-color: #1e1e1e;
                border-radius: 8px;
                margin: 5px;
                padding: 10px;
            }
            QListView::item:selected {
                background-color: #e2c4ea;
                border: 2px solid #a2a2a2;
            }
            QListView::item:hover {
                background-color: #333333;
            }
        """)

        # Set text colors and other styles for labels
        self.setStyleSheet(f"""
            background-color: #2e2e2e;
            color: #e2c4ea;
        """)
        
        # Layout
        layout = QVBoxLayout(self)
        layout.addWidget(self.list_view)

        self.setWindowTitle("Lazy Loading 10,000 Items")
        self.resize(800, 600)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())
