import numpy as np

class Game:

    def __init__(self):
        self.emptyValue = 0
        self.winner = 0
        self.moveSequence = '-'
        self.turn = 1

        #Create the board
        self.board = np.full((6,7), self.emptyValue)

    def move(self, color, position):
        self.moveSequence += str(position)
        column = self.board[:,position]
        for y, chip in enumerate(column):

            #error handling required for the first one since it will reference past the end of the array
            try:
                if chip == self.emptyValue and column[y+1] != self.emptyValue:
                    column[y] = color
                    break
            except IndexError:
                if chip == self.emptyValue:
                    column[y] = color
                    break
        else:
            #Invalid move, try again
            return False

        #Return true if move was accepted and change turn
        self.turn *= -1
        return True

    def legalMoves(self):
        if self.over():
            return np.array([])
        else:
            #gets all the legal moves and makes it into a 1D array (it starts as a tuple, then when converted is 2D so must be raveled
            return np.asarray(np.where(self.board[0] == 0)).ravel()

    def over(self, feedback = False):
        board = self.board

        #for ties
        if self.emptyValue not in board:
            return True

        for y, row in enumerate(board):
            for x, chip in enumerate(row):
                if chip != self.emptyValue:
                    #check all around the chip for matching ones
                    #Only have to check one direction because other direction will be checked by other chips

                    #horizontal
                    try:
                        if chip == row[x+1] == row[x+2] == row[x+3]:
                            self.winner = chip
                            if feedback:
                                print(f'Win found from x:{x} to x:{x+3}, at y:{y}')
                            return True
                    except IndexError:
                        pass

                    #vertical
                    try:
                        if chip == board[y+1][x] == board[y+2][x] == board[y+3][x]:
                            self.winner = chip
                            if feedback:
                                print(f'Win found from y:{y} to y:{y + 3}, at x:{x}')
                            return True
                    except IndexError:
                        pass

                    #diagonal 1
                    try:
                        if chip == board[y+1][x+1] == board[y+2][x+2] == board[y+3][x+3]:
                            self.winner = chip
                            if feedback:
                                print(f'Win found from x:{x}, y:{y} to x:{x + 3}, y:{y + 3}')
                            return True
                    except IndexError:
                        pass

                    #diagonal 2
                    try:
                        if chip == board[y-1][x+1] == board[y-2][x+2] == board[y-3][x+3]:
                            self.winner = chip
                            if feedback:
                                print(f'Win found from x:{x}, y:{y} to x:{x + 3}, y:{y - 3}')
                            return True
                    except IndexError:
                        pass
        #Return False if no wins detected
        return False

    def empty(self):
        return not 1 in self.board or not -1 in self.board

    #validated, works correctly
    def previousPosition(self):
        if not self.empty():
            #print(f'Original game sequence: {self.moveSequence} for board:\n{self.board}\n\n')
            previousPosition = self.copy()
            previousPosition.moveSequence = self.moveSequence[:-1]
            previousPosition.turn *= -1
            column = previousPosition.board[:, int(self.moveSequence[-1])]
            for y, chip in enumerate(column):
                if chip != self.emptyValue:
                    column[y] = self.emptyValue
                    break
            #print(f'New game sequence: {previousPosition.moveSequence} for board:\n{previousPosition.board}\n\n')
            return previousPosition

    def copy(self):
        copiedGame = Game()
        copiedGame.board = np.copy(self.board)
        copiedGame.turn = self.turn
        copiedGame.moveSequence = self.moveSequence
        return copiedGame

#Two player game if run directly (for testing)
if __name__ == "__main__":
    game = Game()
    color = -1
    while not game.over():
        print(game.board)
        move = int(input(f"{color}, enter your move: \nLegal moves: {game.legalMoves()}"))
        if game.move(color, move):
            if color == -1:
                color = 1
            else:
                color = -1
    print(f"The winner is {game.winner}")


