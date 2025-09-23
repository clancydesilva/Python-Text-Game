#123436262 - Clancy DeSilva
import random
class Character(object):
    def __init__(self, hp, mp, skills):
        self._hp = hp
        self._mp = mp
        self._skills = skills #list

    def getHp(self):
        return self._hp
    
    def setHp(self,newHp):
        self._hp = newHp

    def getMp(self):
        return self._mp
    
    def setMp(self,newMp):
        self._hp = newMp

    def getSkills(self):
        from index import skillIndex
        skills = []
        for n in self._skills:
            skills.append(skillIndex[n][0])
        return skills
    
    def updateSkills(self):
        from index import skillIndex
        availableSkills = [f"{skillIndex[skill][0]} ({n+1})" for n, skill in enumerate(skillIndex.keys())]
        print(availableSkills)
        skillNo = int(input("Enter skill number you wish to add: "))
        self._skills.append(skillNo)

    hp = property(getHp, setHp)
    mp = property(getMp, setMp)

class Hero(Character):
    def __init__(self, hp, mp, skills, inventory, name, type):
        super().__init__(hp, mp, skills)
        self._name = name
        self._type = type
        self._inventory = inventory

    def getInventory(self):
        return self._inventory

    def updateInventory(self,item,number):
        self._inventory[item] = number
        return f"{number} {item}(s) added to inventory."
    
    def lootMonster(self,monster):
        lootables = monster.displayLoot()
        ans = input("Do you want to loot? (Y/N): ").upper()
        while ans != "Y" and ans != "N":
            ans = input("Invalid input. Do you want to loot? (Y/N): ").upper()
        if ans == "Y":
            for n in range(len(lootables)):
                print(f"{lootables[n]} ({n+1})")
            loot = int(input("Which item do you want? (You may only choose one) (Enter number): "))
            self.updateInventory(lootables[loot-1],1)
            #print 'item added to inventory' and current inventory
        else:
            return
    
    #def levelUp(self):

class Monster(object):
    def __init__(self, type):
        self._type = type
        #hp and mp stats or try to inherit from character

    def getType(self):
        return self._type
    
    def displayLoot(self):
        if self._type == "Goblin":
            self._loot = ["Dirty Rag","Animal Fang"]
            self._skills = ["Jab","Poison Stab"]
        elif self._type == "Skeleton":
            self._loot = ["Broken Bow","Bone"]
            self._skills = ["Jab","Arrow"]
        return self._loot
    
    def addSkill(self,name):
        from index import enemySkillIndex
        for skill in enemySkillIndex.keys():
            if skill[0] == name:
                self._skills.append(skill)

class Goblin(Monster):
    def __init__(self):
        super().__init__("Goblin")
        self._hp = random.randint(80,100)
        self._mp = 100
    
    def __str__(self):
        return self._type
        
class Skeleton(Monster):
    def __init__(self):
        super().__init__("Skeleton")
        self._hp = random.randint(60,80)
        self._mp = 100
    
    def __str__(self):
        return self._type

class Rest(object):
    def __init__(self, healthRecover):
        self._healthRecover = healthRecover
    
    def __str__(self):
        return "Rest Chamber"
    
    #def sellItems(self):

    #def buyItems(self):

class Map(object):
    def __init__(self):
        self._stages = 15

    def createMap(self):
        self._map = []
        monsterPool = [Goblin(),Skeleton()]
        enemyCounter = 0
        restCounter = 0
        for n in range(self._stages):
            if enemyCounter == 3: #try to make random
                rest = Rest(random.randint(10,20))
                self._map.append(rest)
                restCounter += 1
                enemyCounter = 0
            # elif enemyCounter == 3:
            #     enemy = random.random(monsterPool)
            #     print(enemy.getType())

                
            #elif restCounter == 3:
                #boss creation
            else:
                enemy = random.choice(monsterPool)
                self._map.append(enemy)
                enemyCounter += 1
        
    def showMap(self):
        print([chamber.__str__() for chamber in self._map])


if __name__ == "__main__":
    gameMap = Map()
    gameMap.createMap()  
    gameMap.showMap()

#create room class and boss,miniboss,enemy and rest inherits from that room class perchance
#[enemy,enemy,enemy,miniboss,rest,enemy,enemy,enemy,miniboss,rest,enemy,enemy,enemy,rest,boss]

