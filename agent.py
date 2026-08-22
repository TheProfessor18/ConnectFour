from game import Game
import numpy as np
from model2 import Model
from pickle import dump, load
import torch
from random import random, choice


class Agent:

    def __init__(self, color, exploration = 0):
        self.color = color

        try:
            with open('modelData.pkl', 'rb') as file:
                self.model = load(file)
        except FileNotFoundError:
            self.model = Model()

        self.exploration = exploration

    def getPositionStrengths(self, board, colorToMove):
        moves = {}
        testGame = Game()
        #print(gameObject.board)
        for move in testGame.legalMoves():
            testGame.board = np.copy(board)
            testGame.move(colorToMove, move)
            # add the best move, times own color so that the max will be the lowest if playing as -1
            moves[move] = self.model.get(testGame.board)
        return moves

    def getMove(self, board):
        testGame = Game()
        testGame.board = np.copy(board)
        possibleMoves = {}
        #decide whether to explore to exploit
        if random() > self.exploration:
            for move in testGame.legalMoves():
                testGame.board = np.copy(board)
                testGame.move(self.color, move)
                # add the best move, times own color so that the max will be the lowest if playing as -1
                possibleMoves[move] = self.model.get(testGame.board) * self.color
            bestMove = max(possibleMoves, key=possibleMoves.get)
            return bestMove
        else:
            moveChoices = testGame.legalMoves()
            return np.random.choice(moveChoices)

    def trainBack(self, board, actualStrength, lastMoveColor, verbose = False):
        if verbose:
            print(f'Training\n{board}')
        testGame = Game()
        testGame.board = np.copy(board)
        if not testGame.empty():
            for epochs in range(5):
                self.model.train(board, actualStrength)
            ancestors = testGame.getPreviousPositions(lastMoveColor)
            #print(f'Ancestors\n{ancestors}')
            #ancestorGame = Game()
            for ancestor in ancestors:
                #ancestorGame.board = np.copy(ancestor)
                possibleMoves = self.getPositionStrengths(ancestor, lastMoveColor * -1)
                #print(possibleMoves)
                if lastMoveColor == 1:
                    highestStrength = max(possibleMoves.values())
                else:
                    highestStrength = min(possibleMoves.values())
                highestStrength = float(highestStrength)
                #print(highestStrength)
                self.trainBack(ancestor, highestStrength, lastMoveColor * -1, verbose)




    def saveModel(self):
        self.model.save()

    def findPossibleAncestors(self, board, lastColortoMove):
        testGame = Game()
        testGame.board = np.copy(board)

