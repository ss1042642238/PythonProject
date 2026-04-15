"""
Annual Meeting Lucky Draw Software
Features: Random lottery, scrolling animation, fireworks effects
"""
import sys
import random
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QGridLayout
)
from PyQt5.QtCore import Qt, QTimer, QRectF, QPoint
from PyQt5.QtGui import (
    QFont, QColor, QPalette, QPainter, QPen, QBrush,
    QRadialGradient, QLinearGradient, QPixmap
)
from PyQt5.QtWidgets import QGraphicsEffect
from typing import List, Tuple


class FireworkParticle:
    """Firework particle class"""
    
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.velocity_x = random.uniform(-5, 5)
        self.velocity_y = random.uniform(-5, 5)
        self.alpha = 255
        self.decay = random.uniform(3, 6)
        self.size = random.uniform(2, 5)
    
    def update(self):
        """Update particle position and transparency"""
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.velocity_y += 0.1  # Gravity effect
        self.alpha -= self.decay
        self.size *= 0.98
    
    def is_dead(self):
        """Check if particle is dead"""
        return self.alpha <= 0 or self.size < 0.5


class Firework:
    """Firework class"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.particles = []
        self.colors = [
            QColor(255, 0, 0),    # Red
            QColor(255, 165, 0),  # Orange
            QColor(255, 255, 0),  # Yellow
            QColor(0, 255, 0),    # Green
            QColor(0, 255, 255),  # Cyan
            QColor(0, 0, 255),    # Blue
            QColor(255, 0, 255),  # Purple
            QColor(255, 192, 203),# Pink
        ]
        self.create_particles()
    
    def create_particles(self):
        """Create firework particles"""
        color = random.choice(self.colors)
        num_particles = random.randint(50, 100)
        
        for _ in range(num_particles):
            self.particles.append(FireworkParticle(self.x, self.y, color))
    
    def update(self):
        """Update firework"""
        for particle in self.particles:
            particle.update()
        
        # Remove dead particles
        self.particles = [p for p in self.particles if not p.is_dead()]
    
    def is_dead(self):
        """Check if firework is dead"""
        return len(self.particles) == 0


class FireworksWidget(QWidget):
    """Firework display widget"""
    
    def __init__(self):
        super().__init__()
        self.fireworks = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_fireworks)
        self.timer.start(16)  # ~60 FPS
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setFixedSize(800, 600)
    
    def add_firework(self, x, y):
        """Add firework"""
        self.fireworks.append(Firework(x, y))
    
    def add_random_fireworks(self, count=10):
        """Add random position fireworks"""
        for _ in range(count):
            x = random.randint(100, 700)
            y = random.randint(100, 400)
            self.add_firework(x, y)
    
    def update_fireworks(self):
        """Update fireworks"""
        for firework in self.fireworks:
            firework.update()
        
        self.fireworks = [f for f in self.fireworks if not f.is_dead()]
        self.update()
    
    def paintEvent(self, event):
        """Draw fireworks"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        for firework in self.fireworks:
            for particle in firework.particles:
                color = QColor(particle.color)
                color.setAlpha(int(particle.alpha))
                painter.setBrush(QBrush(color))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(
                    QPoint(int(particle.x), int(particle.y)),
                    int(particle.size), int(particle.size)
                )


class NameCard(QFrame):
    """Name card"""
    
    def __init__(self, name, is_winner=False):
        super().__init__()
        self.name = name
        self.is_winner = is_winner
        self.is_highlighted = False
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setFixedSize(140, 50)
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2C3E50,
                    stop:1 #3498DB
                );
                border-radius: 10px;
                border: 2px solid #2980B9;
            }
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        self.label = QLabel(self.name)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        
        layout.addWidget(self.label)
        self.setLayout(layout)
    
    def set_winner(self):
        """Set as winner"""
        self.is_winner = True
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #E74C3C,
                    stop:1 #F39C12
                );
                border-radius: 10px;
                border: 3px solid #C0392B;
            }
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        self.label.setStyleSheet("color: white; font-size: 18px;")
    
    def set_highlight(self, highlight=True):
        """Set highlight"""
        self.is_highlighted = highlight
        if highlight:
            self.setStyleSheet("""
                QFrame {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #F39C12,
                        stop:1 #F1C40F
                    );
                    border-radius: 10px;
                    border: 3px solid #D68910;
                }
                QLabel {
                    color: white;
                    font-size: 18px;
                    font-weight: bold;
                }
            """)
            self.label.setStyleSheet("color: white; font-size: 18px;")
        else:
            self.setup_ui()
    
    def reset(self):
        """Reset status"""
        self.is_winner = False
        self.is_highlighted = False
        self.setup_ui()


class LuckyDrawWindow(QMainWindow):
    """Annual meeting lucky draw main window"""
    
    def __init__(self):
        super().__init__()
        self.names = self.get_default_names()
        self.current_index = 0
        self.is_running = False
        self.drawn_names = []
        self.winner = None
        self.timer = None
        self.auto_stop_time = 5000  # Auto stop after 5 seconds
        
        self.setup_ui()
        
        # Fireworks widget
        self.fireworks_widget = FireworksWidget()
        self.fireworks_widget.setParent(self)
        self.fireworks_widget.raise_()
        self.fireworks_widget.move(0, 0)
        self.fireworks_widget.hide()
        
        # Animation timer
        self.animate_timer = QTimer(self)
        self.animate_timer.timeout.connect(self.animate_names)
        self.animate_interval = 50  # Animation interval (ms)
    
    def get_default_names(self) -> List[str]:
        """Get default name list"""
        return [
            "Zhang San", "Li Si", "Wang Wu", "Zhao Liu", "Qian Qi",
            "Sun Ba", "Zhou Jiu", "Wu Shi", "Zheng Shiyi", "Wang Shier",
            "Feng Shisan", "Chen Shisi", "Chu Shiwu", "Wei Shiliu", "Jiang Shiqi",
            "Shen Shiba", "Han Shijiu", "Yang Ershi", "Zhu Eryiyi", "Qin Erer"
        ]
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("Lucky Draw")
        self.setFixedSize(900, 700)
        self.center_window()
        
        # Set gradient background
        self.set_gradient_background()
        
        # Main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title_label = self.create_title_label()
        main_layout.addWidget(title_label)
        
        # Winner display area
        winner_frame = self.create_winner_display()
        main_layout.addWidget(winner_frame)
        
        # Participant name list
        names_frame = self.create_names_grid()
        main_layout.addWidget(names_frame)
        
        # Button area
        button_frame = self.create_buttons()
        main_layout.addWidget(button_frame)
        
        # Status bar
        self.status_label = QLabel("Ready - Click Start to begin")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                background: rgba(0, 0, 0, 0.3);
                padding: 8px;
                border-radius: 5px;
            }
        """)
        main_layout.addWidget(self.status_label)
    
    def set_gradient_background(self):
        """Set gradient background"""
        palette = self.palette()
        gradient = QLinearGradient(0, 0, 0, 700)
        gradient.setColorAt(0.0, QColor(44, 62, 80))
        gradient.setColorAt(0.5, QColor(52, 152, 219))
        gradient.setColorAt(1.0, QColor(44, 62, 80))
        palette.setBrush(QPalette.Window, QBrush(gradient))
        self.setPalette(palette)
        self.setAutoFillBackground(True)
    
    def create_title_label(self) -> QLabel:
        """Create title"""
        title_label = QLabel("Lucky Draw 2024")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Microsoft YaHei", 32, QFont.Bold))
        title_label.setStyleSheet("""
            QLabel {
                color: #F1C40F;
                text-shadow: 3px 3px 6px rgba(0, 0, 0, 0.5);
                padding: 20px;
            }
        """)
        return title_label
    
    def create_winner_display(self) -> QFrame:
        """Create winner display area"""
        frame = QFrame()
        frame.setFixedHeight(150)
        frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(231, 76, 60, 0.2),
                    stop:1 rgba(241, 196, 15, 0.2)
                );
                border-radius: 15px;
                border: 3px solid rgba(241, 196, 15, 0.5);
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setAlignment(Qt.AlignCenter)
        
        # Scrolling label
        self.scroll_label = QLabel("Click Start to Draw")
        self.scroll_label.setAlignment(Qt.AlignCenter)
        self.scroll_label.setFont(QFont("Microsoft YaHei", 24, QFont.Bold))
        self.scroll_label.setStyleSheet("""
            QLabel {
                color: white;
                padding: 10px;
            }
        """)
        layout.addWidget(self.scroll_label)
        
        return frame
    
    def create_names_grid(self) -> QFrame:
        """Create participant name grid"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background: rgba(0, 0, 0, 0.2);
                border-radius: 15px;
                padding: 15px;
            }
        """)
        
        layout = QGridLayout(frame)
        layout.setSpacing(10)
        
        self.name_cards = []
        for i, name in enumerate(self.names):
            row = i // 5
            col = i % 5
            card = NameCard(name)
            self.name_cards.append(card)
            layout.addWidget(card, row, col)
        
        return frame
    
    def create_buttons(self) -> QFrame:
        """Create buttons"""
        frame = QFrame()
        frame.setFixedHeight(80)
        layout = QHBoxLayout(frame)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)
        
        # Start button
        self.start_button = QPushButton("Start")
        self.start_button.setFixedSize(180, 50)
        self.start_button.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        self.start_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #27AE60,
                    stop:1 #2ECC71
                );
                color: white;
                border: none;
                border-radius: 25px;
                padding: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #229954,
                    stop:1 #27AE60
                );
            }
            QPushButton:pressed {
                background: #1E8449;
            }
            QPushButton:disabled {
                background: #7F8C8D;
            }
        """)
        self.start_button.clicked.connect(self.toggle_lottery)
        layout.addWidget(self.start_button)
        
        # Reset button
        self.reset_button = QPushButton("Reset")
        self.reset_button.setFixedSize(120, 50)
        self.reset_button.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        self.reset_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #7F8C8D,
                    stop:1 #95A5A6
                );
                color: white;
                border: none;
                border-radius: 25px;
                padding: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #707B7C,
                    stop:1 #7F8C8D
                );
            }
            QPushButton:pressed {
                background: #5D6D7E;
            }
        """)
        self.reset_button.clicked.connect(self.reset_lottery)
        layout.addWidget(self.reset_button)
        
        return frame
    
    def center_window(self):
        """Center window"""
        screen = QApplication.desktop().screenGeometry()
        window = self.geometry()
        x = (screen.width() - window.width()) // 2
        y = (screen.height() - window.height()) // 2
        self.move(x, y)
    
    def toggle_lottery(self):
        """Toggle lottery status"""
        if not self.is_running:
            self.start_lottery()
        else:
            self.stop_lottery()
    
    def start_lottery(self):
        """Start lottery"""
        if len(self.drawn_names) >= len(self.names):
            self.status_label.setText("Everyone has won! Click Reset to start over")
            return
        
        self.is_running = True
        self.start_button.setText("Stop")
        self.start_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #C0392B,
                    stop:1 #E74C3C
                );
                color: white;
                border: none;
                border-radius: 25px;
                padding: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #A93226,
                    stop:1 #C0392B
                );
            }
            QPushButton:pressed {
                background: #922B21;
            }
        """)
        self.status_label.setText("Drawing in progress...")
        
        # Get undrawn names
        available_names = [name for name in self.names if name not in self.drawn_names]
        
        # Start scrolling animation
        self.timer = QTimer(self)
        self.timer.timeout.connect(lambda: self.animate_names(available_names))
        self.timer.start(self.animate_interval)
        
        # Auto stop timer
        self.auto_stop_timer = QTimer(self)
        self.auto_stop_timer.setSingleShot(True)
        self.auto_stop_timer.timeout.connect(self.stop_lottery)
        self.auto_stop_timer.start(self.auto_stop_time)
    
    def animate_names(self, available_names=None):
        """Animate scrolling names"""
        if available_names is None:
            available_names = [name for name in self.names if name not in self.drawn_names]
        
        if available_names:
            random_name = random.choice(available_names)
            self.scroll_label.setText(random_name)
            
            # Randomly highlight a card
            self.clear_highlights()
            random_card = random.choice(self.name_cards)
            random_card.set_highlight(True)
    
    def clear_highlights(self):
        """Clear highlights"""
        for card in self.name_cards:
            card.set_highlight(False)
    
    def stop_lottery(self):
        """Stop lottery"""
        if not self.is_running:
            return
        
        self.is_running = False
        self.timer.stop()
        self.auto_stop_timer.stop()
        
        # Get undrawn names
        available_names = [name for name in self.names if name not in self.drawn_names]
        
        # Randomly select winner
        if available_names:
            self.winner = random.choice(available_names)
            self.drawn_names.append(self.winner)
            
            # Display winner
            self.scroll_label.setText(f"Winner: {self.winner}!")
            self.scroll_label.setStyleSheet("""
                QLabel {
                    color: #F1C40F;
                    font-size: 32px;
                    font-weight: bold;
                    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
                    padding: 10px;
                }
            """)
            
            # Highlight winner card
            self.clear_highlights()
            for card in self.name_cards:
                if card.name == self.winner:
                    card.set_winner()
                    break
            
            # Show fireworks
            self.show_fireworks()
            
            # Update status
            self.status_label.setText(f"Winner: {self.winner}! ({len(self.drawn_names)}/{len(self.names)})")
            
            # Update button
            self.start_button.setText("Start")
            self.start_button.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #27AE60,
                        stop:1 #2ECC71
                    );
                    color: white;
                    border: none;
                    border-radius: 25px;
                    padding: 10px;
                }
                QPushButton:hover {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #229954,
                        stop:1 #27AE60
                    );
                }
                QPushButton:pressed {
                    background: #1E8449;
                }
                QPushButton:disabled {
                    background: #7F8C8D;
                }
            """)
            
            # Disable start button if everyone has won
            if len(self.drawn_names) >= len(self.names):
                self.start_button.setEnabled(False)
    
    def show_fireworks(self):
        """Show fireworks"""
        self.fireworks_widget.show()
        self.fireworks_widget.add_random_fireworks(15)
        
        # Hide fireworks after 3 seconds
        QTimer.singleShot(3000, self.hide_fireworks)
    
    def hide_fireworks(self):
        """Hide fireworks"""
        self.fireworks_widget.hide()
    
    def reset_lottery(self):
        """Reset lottery"""
        self.is_running = False
        if self.timer:
            self.timer.stop()
        if self.auto_stop_timer:
            self.auto_stop_timer.stop()
        
        self.drawn_names = []
        self.winner = None
        self.scroll_label.setText("Click Start to Draw")
        self.scroll_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 24px;
                font-weight: bold;
                padding: 10px;
            }
        """)
        
        # Reset all cards
        for card in self.name_cards:
            card.reset()
        
        self.clear_highlights()
        self.hide_fireworks()
        
        self.start_button.setEnabled(True)
        self.start_button.setText("Start")
        self.status_label.setText("Reset complete - Click Start to begin")


def main():
    """Main function"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = LuckyDrawWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
