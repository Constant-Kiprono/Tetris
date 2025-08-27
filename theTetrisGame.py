import turtle, random

SCALE = 32
SHAPES = {
    'O':[(4,21), (5,21), (4,22), (5,22)],
    'I':[(3,21), (4,21), (5,21), (6,21)],
    'S':[(4,21), (5,21), (5,22), (6,22)],
    'Z':[(4,22), (5,22), (5,21), (6,21)],
    'L':[(4,23), (4,22), (4,21), (5,21)],
    'J':[(4,21), (5,21), (5,22), (5,23)],
    'T':[(4,22), (5,22), (5,21), (6,22)]
}
KEYS = list(SHAPES.keys())
COLORS = {
    'O': 'yellow2',
    'I': 'cyan',
    'S': 'red',
    'Z': 'lawngreen',
    'L': 'orange2',
    'J': 'blue3',
    'T': 'DarkOrchid3'
}

class Game:
    def __init__(self):
        #Seting the window size based on SCALE below.
        turtle.setup(SCALE * 12 + 20, SCALE * 22 + 20)

        #Bottom left corner of screen is (-1.5, -1.5)
        #Top right corner is (10.5, 20.5)

        turtle.setworldcoordinates(-1.5, -1.5, 10.5, 20.5)
        cv = turtle.getcanvas()
        cv.adjustScrolls()

        #Ensure turtle is running as fast as possible
        turtle.hideturtle()
        turtle.delay(0)
        turtle.speed(0)
        turtle.tracer(0, 0)

        #Draw rectangular play area, height 20, width 10
        turtle.bgcolor('black')
        turtle.pencolor('white')
        turtle.penup()
        turtle.setpos(-0.525, -0.525)
        turtle.pendown()
        
        for i in range(2):
            turtle.forward(10.05)
            turtle.left(90)
            turtle.forward(20.05)
            turtle.left(90)

        self.active = Block()
        #This is the block that is currently falling
        turtle.ontimer(self.gameloop, 300)

        #Creating a list to represent the occupied squares in the game with 20 rows and 10 cols
        #Preset values are False
        rows = 25
        cols = 10
        #self.occupied here starts of holding none, then gets filled in with False, then holds square objects per line 135
        self.occupied = [[None for _ in range(cols)] for _ in range(rows)]
        for i in range(rows):
            for j in range(cols):
                self.occupied[i][j] = False


        # These move the blocks left, right, drop down or rotates it once the left, right, down or space bar respectively when those keys are pressed
        turtle.onkeypress(self.callrotate, 'space')
        turtle.onkeypress(self.drop_down, 'Down')
        turtle.onkeypress(self.move_left, 'Left')
        turtle.onkeypress(self.move_right, 'Right')
        #These three lines must alwaus be at the BOTTOM of __init__


        turtle.update()
        turtle.listen()
        turtle.mainloop()

    # Animates the game so that it looks realistic while the block is falling
    #This function is called every 300 milliseconds
    def gameloop(self):
        if self.active.valid(0,-1,self.occupied):
            self.active.move(0,-1)
        else:
            #If the block is not valid, then a new block is created at the top screen
            #Then occupied is changed from False to True for the space the old block occupied
            for square in self.active.squares:
                x = int(square.xcor())
                y = int(square.ycor())
                self.occupied[y][x] = square #self.occupied now holds square objects instead of true or false
            #this calls clear lines to check if any lines need to be cleared.    
            self.clear_lines()
            self.active = Block()
        turtle.update()
        turtle.ontimer(self.gameloop, 300)

    #Moves the blocks left
    def move_left(self):
        if self.active.valid(-1,0,self.occupied):
            self.active.move(-1,0)
            turtle.update()

    #Moves the blocks to the right
    def move_right(self):
        if self.active.valid(1,0,self.occupied):
            self.active.move(1,0)
            turtle.update()

    #Drops the block all the way down to an open possition
    def drop_down(self):
        while self.active.valid(0,-1,self.occupied):
            self.active.move(0,-1)
        turtle.update()
    
    #This rotates the blocks 90 degrees clockwise
    def callrotate(self):
        self.active.rotate_block(self.occupied)
        turtle.update()

    #This function clears lines when a full line is filled in the game
    def clear_lines(self):
        for y in range(25):
            full = all(self.occupied[y][x] for x in range(10))
            if full:
                #If full is true, it removes all the squares at this row(y)
                for x in range(10):
                    square = self.occupied[y][x]
                    if square:
                        square.hideturtle()
                        del square #This isn't required because python automatically cleans up unused variables behind the scenes
                    self.occupied[y][x] = False

                #This part moves everything else above the line 1 line down
                #Basically by checks if theres a square in that row(y)col(x) then moves it down by one
                for above_y in range(y+1, 25):
                    for x in range(10):
                        moving_square = self.occupied[above_y][x]
                        if moving_square:
                            moving_square.sety(moving_square.ycor() - 1)
                            self.occupied[above_y - 1][x] = moving_square
                            self.occupied[above_y][x] = False



class Square(turtle.Turtle):
    def __init__(self, x, y, color):
        turtle.Turtle.__init__(self)
        self.shape('square')
        self.shapesize(SCALE/20)

        self.speed(0)
        self.fillcolor(color)
        self.pencolor('gray')
        self.penup()
        self.goto(x, y)

    def getxy_cord(self):
        return [self.xcor(),self.ycor()]
    
    def setxy_cords(self, x, y):
        self.goto(x, y)



class Block:
    def __init__(self):
        self.squares = []
        self.rand_key_shape = random.choice(KEYS)
        
        
        #Makes the squares into shapes and colors it
        for cords_tupl in SHAPES[self.rand_key_shape]:
            xcordin = cords_tupl[0]
            ycordin = cords_tupl[1]
            self.squares.append(Square(xcordin,ycordin, COLORS[self.rand_key_shape]))
        
        #Gets the pivot after the block is created
        self.pivot = self.squares[0]

    # Moves the square to a desired position   
    def move(self, dx, dy):
        for square in self.squares:
            xcord = square.xcor() + dx
            ycord = square.ycor() + dy
            square.goto(xcord, ycord)

    #Checks to see if the blocks are within bounds
    #Checks to see if a space is occupied
    def valid(self, dx, dy, occupied_list):
        for square in self.squares:
            x = int(square.xcor() + dx)
            y = int(square.ycor() + dy)
            
            if not (0 <= x <= 9 and 0 <= y <= 24):
                return False
            elif occupied_list[y][x]:
                return False
        
        return True
    
    #Rotates the block. It creates a pivot, then rotates all the other squares around that pivot
    def rotate_block(self, occupied_list):
        #Using the first square as a pivot and getting its cordinates
        pivot_x = self.squares[0].xcor()
        pivot_y = self.squares[0].ycor()

        #A place to store the new potential positions of each square before applying them
        new_positions = []

        #Going trough each square
        for square in self.squares:
            # Relative to pivot
            dx = square.xcor() - pivot_x
            dy = square.ycor() - pivot_y

            # Clockwise rotation
            new_x = pivot_x + dy
            new_y = pivot_y - dx

            # Check bounds to see if rotation is valid. Stops the function if it is not valid but the return statement with no value
            if not (0 <= new_x <= 9 and 0 <= new_y <= 24):
                return  # Cancel rotation
            if occupied_list[int(new_y)][int(new_x)]:
                return  # Cancel rotation


            new_positions.append((new_x, new_y))

        # All good? Apply rotation
        for i, square in enumerate(self.squares):
            square.goto(new_positions[i][0], new_positions[i][1])


if __name__ == '__main__':
    Game()