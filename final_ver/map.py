#123436262 - Clancy DeSilva
import random
from monster import Goblin,Skeleton
class Rest(object):
    def __init__(self, hpRecover):
        self.hpRecover = hpRecover
    
    def heal(self,hero):
        '''
        Adds a random value to hero.hp but not exceeding hero.maxHp

        Args:
            hero -> the hero object whose hp is being increased
        
        Returns:
            prints out amount of hp recovered and current hp and maxHp

        Raises:
            N/A
        '''
        hpLost = hero.maxHp - hero.hp
        if hpLost >= self.hpRecover:
            hero.hp += self.hpRecover
            print(f"Recovered {self.hpRecover}hp, current hp: {hero.hp}/{hero.maxHp}")
        else:
            hero.hp = hero.maxHp
            print(f"Recovered {hpLost}hp, current hp: {hero.hp}/{hero.maxHp}")

    def __str__(self):
        return "Rest Chamber"
    
    #def sellItems(self):

    #def buyItems(self):

class Map(object):
    def __init__(self):
        self._stages = 15

    def createMap(self):
        '''
        Creates the stages that the hero will be fighting in, chooses at random from a pool of Monster objects and every
        4th stage is a Rest object that recovers hero's hp

        Args:
            N/A

        Returns:
            N/A
        
        Raises:
            N/A
        '''
        self._map = []
        monsterPool = [Goblin,Skeleton]
        enemyCounter = 0
        restCounter = 0
        for _ in range(self._stages):
            if enemyCounter == 3: #try to make random
                rest = Rest(random.randint(10,40))
                self._map.append(rest)
                restCounter += 1
                enemyCounter = 0
            else:
                enemy_class = random.choice(monsterPool)
                enemy = enemy_class()
                self._map.append(enemy)
                enemyCounter += 1

    def getMap(self):
        '''
        Getter for the Map object as a list of objects

        Args:
            N/A

        Returns:
            list of Monster and/or Rest objects

        Raises:
            N/A
        '''
        return self._map
    
    # def  __iter__(self):
    #     return self._map
        
    def showMap(self):
        '''
        Getter for the Map object as a list of strings

        Args:
            N/A

        Returns:
            list of strings

        Raises:
            N/A
        '''
        print([chamber.__str__() for chamber in self._map])