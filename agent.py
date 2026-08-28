from game import Game
import numpy as np
from pickle import load
from multiprocessing import Process, Pipe
from time import sleep
from random import choice

class Entry:
    def __init__(self, gameObject):
        self.position = gameObject
        self.legalMoves = gameObject.legalMoves()
        self.winningMoves = []
        self.losingMoves = []

    def printData(self):
        print(f'{self.position.turn} to move, looking at\n{self.position.board}\nsequence: {self.position.moveSequence}\nLosing moves: {self.losingMoves}\nWinning moves: {self.winningMoves}')


class Agent:

    def __init__(self, agentColor, gameObject):
        self.color = agentColor
        self.game = gameObject
        self.database = {}

        #set up background searching process
        self.mainConn, searchConn = Pipe()
        backgroundSearch = Process(target=self.backgroundSearch, args=(searchConn,))
        backgroundSearch.start()
        self.mainConn.send('Main Ready')

        #Wait for the background search to be ready before allowing the main program to continue.
        waitingForSub = True
        while waitingForSub:
            if self.mainConn.poll():
                if self.mainConn.recv() == 'Subprocess Ready':
                    waitingForSub = False
            sleep(0.5)

    def opponentMove(self):
        if not self.game.over():
            self.mainConn.send(self.game)

            # get an updated copy of the database
            waitingForResponse = True
            while waitingForResponse:
                if self.mainConn.poll():
                    positionData = self.mainConn.recv()
                    waitingForResponse = False
                sleep(0.5)

    def move(self):
        #send the background search an updated copy of the game
        self.mainConn.send(self.game)

        #get an updated copy of the database
        waitingForResponse = True
        while waitingForResponse:
            if self.mainConn.poll():
                positionData = self.mainConn.recv()
                waitingForResponse = False
            sleep(0.5)
        print(f'Response received (database to move function)')

        print(positionData.legalMoves, positionData.winningMoves, positionData.losingMoves)
        if positionData.winningMoves:
           move = positionData.winningMoves[0]
        else:
            possibleMoves = np.setdiff1d(positionData.legalMoves, positionData.losingMoves)
            try:
                move = choice(possibleMoves)
            except IndexError:
                print(f'Agent for {self.color} lost')
                move = positionData.legalMoves[0]

        self.game.move(self.color, move)

    def backgroundSearch(self, connectionToMain):

        movesPerRound = 500
        game = Game()
        focus = game.moveSequence

        database = {game.moveSequence:Entry(game)}
        inprocess = [database[game.moveSequence]]
        nextRound = []

        print('Background search starting...')
        while True:

            #check for messages
            if connectionToMain.poll():
                message = connectionToMain.recv()
                print(f'Message received: {message}')
                if message == 'Main Ready':
                    connectionToMain.send('Subprocess Ready')
                else:
                    #return the current form of the database for the program to process, and also adjust search focus
                    focus = message.moveSequence
                    connectionToMain.send(database[focus])
                    print('Database sent')

            for position in inprocess[:movesPerRound]:
                if focus in position.position.moveSequence:
                    for move in position.legalMoves:
                        testGame = position.position.copy()
                        testGame.move(position.position.turn, move)
                        if testGame.over() and testGame.winner == position.position.turn:
                            position.winningMoves.append(move)
                            self.updateAncestors(position, database)
                        else:
                            newEntry = Entry(testGame.copy())
                            database[testGame.moveSequence] = newEntry
                            nextRound.append(newEntry)

            inprocess = inprocess[movesPerRound:] + nextRound[:]
            nextRound = []

    def updateAncestors(self, position, database, thisround = 1):
        parent = position.position.previousPosition()
        parentData = database[parent.moveSequence]
        if int(position.position.moveSequence[-1]) not in parentData.losingMoves:
            parentData.losingMoves.append(int(position.position.moveSequence[-1]))


        if set(parentData.losingMoves) == set(parentData.legalMoves):
            grandparent = parent.previousPosition()
            grandparentData = database[grandparent.moveSequence]
            if int(parent.moveSequence[-1]) not in grandparentData.winningMoves:
                grandparentData.winningMoves.append(int(parent.moveSequence[-1]))

            self.updateAncestors(grandparentData, database, thisround + 1)