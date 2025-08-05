import sys
from PyQt5.QtWidgets import QApplication, QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsRectItem
from PyQt5.QtGui import QBrush, QColor, QKeyEvent, QPen
from PyQt5.QtCore import QTimer, Qt

# Constants
GRAVITY = 0.5
JUMP_STRENGTH = -10
MOVE_SPEED = 5
GROUND_Y = 500 # The y-coordinate of the ground

class Platform(QGraphicsRectItem):
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height)
        self.setRect(0, 0, width, height)
        self.setPos(x, y)
        self.setBrush(QBrush(QColor("brown")))
        self.setPen(QPen(Qt.NoPen))

class Ball(QGraphicsEllipseItem):
    def __init__(self, platforms):
        super().__init__(0, 0, 30, 30)
        self.setBrush(QBrush(QColor(255, 0, 0)))
        self.vx = 0  # Horizontal velocity
        self.vy = 0  # Vertical velocity
        self.jumping = False
        self.platforms = platforms 
    
    def update(self):
        self.vy += GRAVITY  # Apply gravity

        new_x = self.x() + self.vx
        new_y = self.y() + self.vy

        #Platform collision
        collided = False
        for platform in self.platforms:
            if self.collidesWithItem(platform) and self.vy >= 0:
                print("Collided with platform at:", platform.x(), platform.y())

                #is ball falling onto the platform
                if self.y() + self.rect().height() <= platform.y()+ 10:
                    new_y = platform.y() - self.rect().height()
                    self.vy = 0
                    self.jumping = False
                    collided = True
                    break

        # Ground collision
        if new_y + self.rect().height() >= GROUND_Y:
            new_y = GROUND_Y - self.rect().height()
            self.vy = 0
            self.jumping = False
            collided = True
        
        if not collided:
            self.jumping = True

        self.setPos(new_x, new_y)
    
    def jump(self):
        if not self.jumping:
            self.vy = JUMP_STRENGTH
            self.jumping = True

class Game(QGraphicsView):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Bounce Game")
        self.setFixedSize(800, 600)

        self.scene = QGraphicsScene(0, 0, 800, 600)
        self.setScene(self.scene)

        #Create platforms
        self.platforms = []
        self.create_platform(200, 450, 100, 20)
        self.create_platform(400, 300, 100, 20)
        self.create_platform(600, 200, 100, 20)

        # Add ball
        self.ball = Ball(self.platforms)
        self.ball.setPos(100, 300)
        self.scene.addItem(self.ball)

        # Add ground
        self.scene.addRect(0, GROUND_Y, 800, 100, QPen(Qt.NoPen), QBrush(QColor(0, 255, 0)))

        # Game loop
        self.timer = QTimer()
        self.timer.timeout.connect(self.game_loop)
        self.timer.start(16)  # Approximately 60 FPS

    def game_loop(self):
        self.ball.update()

    def create_platform(self, x, y, width, height):
        platform = Platform(x, y, width, height)
        self.scene.addItem(platform)
        self.platforms.append(platform)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Left:
            self.ball.vx = -MOVE_SPEED
        elif event.key() == Qt.Key_Right:
            self.ball.vx = MOVE_SPEED
        elif event.key() == Qt.Key_Space:
            self.ball.jump()
    
    def keyReleaseEvent(self, event: QKeyEvent):
        if event.key() in (Qt.Key_Left, Qt.Key_Right):
            self.ball.vx = 0

if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = Game()
    game.show()
    sys.exit(app.exec_())