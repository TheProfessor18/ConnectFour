from game import Game
from agent import Agent
from time import sleep
from pickle import dump

if __name__ == '__main__':

    game = Game()
    agent = Agent(-1, game)

    color = 1

    sleep(5)
    try:
        while not game.over():
            if color == 1:
                move = int(input(f"{color}, enter your move: "))
                if game.move(color, move):
                    color *= -1
                    agent.updateFocus()
                else:
                    print('Invalid move, try again')
            else:
                sleep(5)
                agent.move()
                color *= -1
            print(game.board)

        print(f"The winner is {game.winner}")
    except:
        with open('database.pkl', 'wb') as file:
            dump(agent.database, file)
