from game.client.user_client import UserClient
from game.common.avatar import Avatar
from game.common.enums import ObjectType, ActionType
from game.common.map.game_board import GameBoard
from game.constants import *

class Client(UserClient):

    def __init__(self):
        super().__init__()
        self.step = 0
        self.loop_num = 1
        self.isRunLoopStart = True
        self.timer = 0
        self.hasRunOnceLoop1 = False
        self.lowBatteryVent = -1
        self.dangerBison = False
        self.generator_health = 3
        self.health_step = -1
        self.dangerBisonCounter = -1
        self.runOnceDanger = True

    def team_name(self) -> str:
        """
        Allows the team to set a team name.
        :return: Your team name
        """
        return "The Soup Group"
    
    def move_to_waypoint(self, avatar: Avatar, waypoint:Vector):
        if avatar.position is not None:
            direction = avatar.position.direction_to(waypoint)
            if abs(direction.x) == abs(direction.y):
                direction.x = 0
            move_action = DIRECTION_TO_MOVE.get(direction)
            return move_action
        return None
    
    def on_tile_increase(self, avatar: Avatar, waypoint:Vector):
        if avatar.position is not None:
            if avatar.position.x ==  waypoint.x and avatar.position.y ==  waypoint.y:
                self.step +=1
                return True
        return False
    
    def move(self, avatar: Avatar, waypoint:Vector):
        self.on_tile_increase(avatar, waypoint)
        return self.move_to_waypoint(avatar, waypoint)

    def take_turn(self, turn: int, world: GameBoard, avatar: Avatar) -> list[ActionType]:
        """
        This is where your AI will decide what to do.
        :param turn:        The current turn of the game.
        :param actions:     This is the actions object that you will add effort allocations or decrees to.
        :param world:       Generic world information
        """
        actions = []

        if avatar.position is not None:
            coin_loop = Vector(12,2)
            coin = Vector(4,6)
            scrap_loop = Vector(17,4)
            scrap = Vector(7,8)
            battery = Vector(16,1)
            batteryBackup = Vector(19,11)
            generator = Vector(2,8)
            abandon_loop = Vector(4, 3)
            vent_left = Vector(8,7)
            vent_left_inside  = Vector(10,7)
            vent_right = Vector(13, 8)
            lowerScrap = Vector(21, 18)
            lowervent = Vector(19, 18)
            lowerGenerator = Vector(28 ,18)
            move_action = None
            
            
            if avatar.health != self.generator_health:
                self.health_step = 0
                self.generator_health = avatar.health
                if avatar.position.y <= 6 and avatar.position.y >= 4:
                    self.health_step = 4
                

            if self.step == 0:
                move_action = self.move(avatar, coin)
            if self.step == 1:    
                move_action = self.move(avatar, scrap)
            if self.step == 2:
                move_action = self.move(avatar, generator)
            if self.step == 3:
                #interaction with generator
                pass
            if self.step == 4:
                move_action = self.move(avatar, scrap)
            
            is_bot_in_loop = False
            #if bot is in loop 1 area
            for x in range (1, 18):
                for y in range(1, 7):
                
                    game_objects = world.get_objects_from(Vector(x, y), ObjectType.DUMB_BOT)
                    if len(game_objects) == 1:
                        is_bot_in_loop = True
                
                if x <= 5:
                    for y in range(1, 12):
                        game_objects = world.get_objects_from(Vector(x, y), ObjectType.DUMB_BOT)
                        if len(game_objects) == 1:
                            is_bot_in_loop = True

            #if bots is in loop 2 area
            self.dangerBison = False
            for x in range (1, 9):
                for y in range(1, 12):
                    game_objects = world.get_objects_from(Vector(x, y), ObjectType.DUMB_BOT)
                    if len(game_objects) == 1:
                        self.dangerBison = True

            #bot has left area 1
            for x in range (8, 18):
                game_objects = world.get_objects_from(Vector(x, 8), ObjectType.DUMB_BOT)
                if len(game_objects) == 1:
                    self.isRunLoopStart = True
                    

            if is_bot_in_loop:
                self.loop_num = 2
                #runOnce
                if self.isRunLoopStart:
                    self.step = 5
                    self.isRunLoopStart = False
                    self.hasRunOnceLoop1 = True
            else:
                self.loop_num = 1
                if self.hasRunOnceLoop1:
                    self.step = 5
                    self.hasRunOnceLoop1 = False
                    self.isRunLoopStart = True

            if avatar.health == 1:
                self.loop_num = 2

            if self.loop_num == 1:
                if self.step == 5:
                    move_action = self.move(avatar, coin_loop)
                if self.step == 6:
                    move_action = self.move(avatar, battery)
                if self.step == 7:
                    move_action = self.move(avatar, scrap_loop)
                if self.step == 8:
                    move_action = self.move(avatar, battery)
                if self.step == 9:
                    move_action = self.move(avatar, scrap_loop)
                if self.step == 10:
                    move_action = self.move(avatar, battery)
                if self.step == 11:
                    move_action = self.move(avatar, scrap_loop)
                if self.step == 12:
                    move_action = self.move(avatar, battery)

                if self.step == 14:
                    move_action = self.move(avatar, coin_loop)
                    self.step = 5
                if self.step == 13:
                    move_action = None
                    self.step +=1 

            #DUMB_BOT is attacking, collect coin and scrap
            if self.loop_num == 2:
                if self.step == 5:
                    move_action = self.move(avatar, abandon_loop)
                if self.step == 6:
                    move_action = self.move(avatar, coin)
                if self.step == 7:
                    self.timer = turn + 35
                    self.step += 1
                if self.step == 8:
                    move_action = self.move_to_waypoint(avatar, scrap)
                    if turn >= self.timer:
                        self.step += 1
                if self.step == 9:
                    self.step = 6
                    move_action = self.move_to_waypoint(avatar, coin)

            #in lower section turn on generator
            if self.health_step == 4:
                move_action = self.move_to_waypoint(avatar, Vector(coin.x, coin.y + 1))
                if avatar.position.x == coin.x and avatar.position.y == coin.y + 1:
                    self.health_step = 1



            #normal turn on generator
            if self.health_step == 0:
                move_action = self.move_to_waypoint(avatar, abandon_loop)
                if avatar.position.x == abandon_loop.x and avatar.position.y == abandon_loop.y:
                    self.health_step = 1
            if self.health_step == 1:
                move_action = self.move_to_waypoint(avatar, coin)
                if avatar.position.x == coin.x and avatar.position.y == coin.y:
                    self.health_step = 2
            if self.health_step == 2:
                move_action = self.move_to_waypoint(avatar, generator)
                if avatar.position.x == generator.x and avatar.position.y == generator.y:
                    self.health_step = 3
            if self.health_step == 3:
                self.step = 3
                self.health_step = -1
            
            
            if self.step == 3:
                move_action = ActionType.INTERACT_LEFT
                self.step += 1

            if self.dangerBison:
                if self.runOnceDanger:
                    self.dangerBisonCounter = 0
                    self.runOnceDanger = False


            if self.dangerBisonCounter == 0:
                move_action = self.move_to_waypoint(avatar, vent_left_inside)
                if avatar.position.x == vent_left_inside.x and avatar.position.y == vent_left_inside.y:
                    self.dangerBisonCounter = 1
            if self.dangerBisonCounter == 1:
                move_action = self.move_to_waypoint(avatar, vent_right)
                if avatar.position.x == vent_right.x and avatar.position.y == vent_right.y:
                    self.dangerBisonCounter = 2
            if self.dangerBisonCounter == 2:
                move_action = self.move_to_waypoint(avatar, batteryBackup)
                if avatar.position.x == batteryBackup.x and avatar.position.y == batteryBackup.y:
                    self.dangerBisonCounter = 3
            if self.dangerBisonCounter == 3 and not self.dangerBison:
                self.dangerBisonCounter = 0
                self.runOnceDanger = True
            if self.dangerBisonCounter == 3 and self.dangerBison:
                move_action = self.move_to_waypoint(avatar, lowerScrap)
                if avatar.position.x == batteryBackup.x and avatar.position.y == batteryBackup.y:
                    self.dangerBisonCounter = 4
            if self.dangerBisonCounter == 4:
                move_action = self.move_to_waypoint(avatar, lowerGenerator)
                if avatar.position.x == lowerGenerator.x and avatar.position.y == lowerGenerator.y:
                    self.dangerBisonCounter = 5
            if self.dangerBisonCounter == 6:
                move_action = self.move_to_waypoint(avatar, lowerScrap)
                if avatar.position.x == lowerScrap.x and avatar.position.y == lowerScrap.y:
                    self.dangerBisonCounter = 7
            if self.dangerBisonCounter == 7:
                move_action = self.move_to_waypoint(avatar, lowervent)
                if avatar.position.x == lowervent.x and avatar.position.y == lowervent.y:
                    self.dangerBisonCounter = 8
            if self.dangerBisonCounter == 8:
                move_action = self.move_to_waypoint(avatar, batteryBackup)
                if avatar.position.x == batteryBackup.x and avatar.position.y == batteryBackup.y:
                    self.dangerBisonCounter = -1



            
            if self.dangerBisonCounter == 5:
                move_action = ActionType.INTERACT_RIGHT
                self.dangerBisonCounter = 6

            #retrieve battery in bottom right
            if avatar.power <= 25 and self.lowBatteryVent == -1 and self.loop_num != 1:
                self.lowBatteryVent = 0
            
            if self.lowBatteryVent == 0:
                move_action = self.move_to_waypoint(avatar, vent_left)
                if avatar.position.x == vent_left.x and avatar.position.y == vent_left.y:
                    self.lowBatteryVent = 1
            if self.lowBatteryVent == 1:
                move_action = self.move_to_waypoint(avatar, vent_right)
                if avatar.position.x == vent_right.x and avatar.position.y == vent_right.y:
                    self.lowBatteryVent = 2
                
            if self.lowBatteryVent == 2:
                move_action = self.move_to_waypoint(avatar, batteryBackup)
                if avatar.position.x == batteryBackup.x and avatar.position.y == batteryBackup.y:
                    self.lowBatteryVent = 3
                    self.timer = turn + 5
            
            if self.lowBatteryVent == 3:
                move_action = None
                if not is_bot_in_loop:
                    move_action = self.move_to_waypoint(avatar, lowerScrap)
                    if avatar.position.x == batteryBackup.x and avatar.position.y == batteryBackup.y:
                        self.dangerBisonCounter = 4
                if turn >= self.timer:
                    self.lowBatteryVent = 4

            if self.lowBatteryVent == 4:
                move_action = self.move_to_waypoint(avatar, vent_right)
                if avatar.position.x == vent_right.x and avatar.position.y == vent_right.y:
                    self.lowBatteryVent = 5
            if self.lowBatteryVent == 5:
                move_action = self.move_to_waypoint(avatar, vent_left)
                if avatar.position.x == vent_left.x and avatar.position.y == vent_left.y:
                    self.lowBatteryVent = 6
            if self.lowBatteryVent == 6:
                self.step = 5
                self.lowBatteryVent = -1


            
                

            print(f"turn: {turn}, step: {self.step}, Loop: {self.loop_num}, Power: {avatar.power}, HP: {avatar.health}, Score: {avatar.score}")
            if move_action is not None:
                actions.append(move_action)

        

        return actions

