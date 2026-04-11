from enum import Enum, auto
from src.index import skillIndex, enemySkillIndex, itemIndex
import random

class GameState(Enum):
    START = auto()
    ENCOUNTER_INFO = auto()
    PLAYER_TURN = auto()
    ENEMY_TURN = auto()
    LOOT = auto()
    ENEMY_FELLED = auto()
    LEVEL_UP_SKILLS = auto()
    REST = auto()
    VICTORY = auto()
    GAME_OVER = auto()

class GameManager:
    def __init__(self, game_map, hero):
        self.map = game_map
        self.hero = hero
        self.chamber_index = 0
        self.current_encounter = None
        self.state = GameState.START
        self.combat_log = ["You have entered a dungeon."]
        self.general_log = []
        self.pending_loot = []  # queue of item keys (ints) to present one at a time
        
    def log(self, text, is_combat=True):
        if is_combat:
            self.combat_log.insert(0, text)
            if len(self.combat_log) > 5:
                self.combat_log.pop()
        else:
            self.general_log.insert(0, text)
            if len(self.general_log) > 5:
                self.general_log.pop()

    def advance_chamber(self):
        if self.chamber_index < len(self.map):
            self.current_encounter = self.map[self.chamber_index]
            self.chamber_index += 1
            if type(self.current_encounter).__name__ == "Rest":
                self.state = GameState.REST
                self.log(f"Progress: {self.chamber_index}/{len(self.map)}", False)
                self.log("You have encountered a Rest Chamber")
            else:
                self.state = GameState.ENCOUNTER_INFO
                self.log(f"Progress: {self.chamber_index}/{len(self.map)}", False)
                self.log(f"You have encountered a {self.current_encounter.getType()}")
        else:
            self.state = GameState.VICTORY
            self.log("Congratulations Hero! You have conquered the dungeon.")

    def heal_rest(self):
        hp_lost = self.hero.maxHp - self.hero.hp
        recovered = min(hp_lost, self.current_encounter.hpRecover)
        self.hero.hp += recovered
        self.log(f"Recovered {recovered}hp")
        self.advance_chamber()

    def player_attack(self, skillUsed):
        dmg = self.hero.useSkill(self.current_encounter, skillUsed)
        self.log(f"{self.hero.name} used {skillIndex[skillUsed][0]} for {dmg} DMG")
        
        if self.current_encounter.hp <= 0:
            self.log(f"{self.current_encounter.getType()} Defeated!")
            self.state = GameState.ENEMY_FELLED
        else:
            self.state = GameState.ENEMY_TURN

    def enemy_attack(self):
        skillUsed = random.choice(self.current_encounter.skills)
        skillDmg = enemySkillIndex[skillUsed][2]
        self.current_encounter.mp -= enemySkillIndex[skillUsed][1]
        self.hero.hp -= skillDmg
        self.log(f"{self.current_encounter.getType()} used {enemySkillIndex[skillUsed][0]} for {skillDmg} DMG")
        
        if self.hero.hp <= 0:
            self.state = GameState.GAME_OVER
            self.log("Hero has died.")
        else:
            self.state = GameState.PLAYER_TURN

    def take_loot(self):
        """Player takes the current pending item and adds it to inventory."""
        if self.pending_loot:
            item_key = self.pending_loot.pop(0)
            item_name = itemIndex[item_key][0]
            self.hero.updateInventory(item_name, 1)
            self.log(f"Looted {item_name}!", False)
        if not self.pending_loot:
            self.advance_chamber()

    def skip_loot(self):
        """Player skips the current pending item."""
        if self.pending_loot:
            self.pending_loot.pop(0)
        if not self.pending_loot:
            self.advance_chamber()

    def use_item(self, item_name):
        """Use a consumable from inventory and log the result."""
        result = self.hero.use_item(item_name)
        self.log(result, is_combat=False)

    def resolve_enemy_felled(self):
        """Called when Next is clicked on the Enemy Felled screen.
        Runs level-up and transitions to loot / skill pick / next chamber."""
        requires_skill = self.hero.levelUp()
        self.hero.recoverMana()
        self.log("Level up! HP/MP increased.")
        self.pending_loot = list(getattr(self.current_encounter, 'loot', []))
        if requires_skill:
            self.state = GameState.LEVEL_UP_SKILLS
        elif self.pending_loot:
            self.state = GameState.LOOT
        else:
            self.advance_chamber()

    def learn_skill(self, skill_no):
        self.hero.updateSkills(skill_no)
        self.log(f"Learned skill: {skillIndex[skill_no][0]}!", False)
        if self.pending_loot:
            self.state = GameState.LOOT
        else:
            self.advance_chamber()