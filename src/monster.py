#123436262 - Clancy DeSilva
import random
class Monster(object):
    def __init__(self, enemy_type):
        self._enemy_type = enemy_type

    def getType(self):
        return self._enemy_type
    
    def useSkill(self,hero):
        '''
        Similar to useSkill for Hero object but chooses skill at random rather than user input

        Args:
            hero -> target of the skill

        Returns:
            prints enemy that attacked, skill used, damage dealt and to whom
        
        Raises:
            N/A
        '''
        from src.index import enemySkillIndex
        print("<----------------------------------Enemy Turn:---------------------------------->")
        print(f"Enemy Health: {self.hp}")
        skillUsed = random.choice(self.skills)
        skillDmg = enemySkillIndex[skillUsed][2]
        self.mp -= enemySkillIndex[skillUsed][1]
        hero.hp -= skillDmg
        print(f"{self.getType()} used {enemySkillIndex[skillUsed][0]} and dealt {skillDmg} damage to {hero._name}")

    def __str__(self):
        return self._enemy_type

class Goblin(Monster):
    def __init__(self):
        super().__init__("Goblin")
        self.hp = 100
        self.mp = 100
        self.loot = [2, 3, 0]  # Dirty Rag, Animal Fang, Health Potion
        self.skills = [1,3]
        
class Skeleton(Monster):
    def __init__(self):
        super().__init__("Skeleton")
        self.hp = 80
        self.mp = 100
        self.loot = [4, 5, 1]  # Broken Bow, Bone, Mana Potion
        self.skills = [1,2]