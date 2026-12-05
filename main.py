from pygame import mixer
import sys
import time
import threading
import os
import random
if os.name == 'nt':
    import msvcrt
else:
    import termios


# CLASS: Defines a blueprint for the audio_handler object.
class AudioMaster:
    """
    Controls audio playback using pygame mixer for sound effects.

    Attributes:
        __volume (float): Current volume level (0.0 to 1.0).
    """
    def __init__(self) -> None:
        mixer.init()
        self.__volume = 1.0 # ATTRIBUTE: ENCAPSULATED (private) data specific to this class.
    
    # SETTER METHOD: method that helps change data in private/protected attributes through public methods without the need of directly accessing those attributes.
    def set_volume(self, new_volume: float):
        """
        Updates the internal volume level.

        Args:
            new_volume (float): Volume between 0.0 and 1.0.
        """
        self.__volume = new_volume
        mixer.music.set_volume(self.__volume)
    
    # STATIC + PRIVATE METHOD: method that does not manipulate or access attributes/methods from this class and cannot be called outside this class.
    @staticmethod
    def __initialise_sound_effect(audio_path: str):
        """
        Initialises a sound effect from the specified file path.

        Args:
            audio_path (str): Path to the sound effect file (e.g., .mp3 or .wav).
        """
        sound_object = mixer.Sound(audio_path)
        sound_object.play()
        time.sleep(sound_object.get_length())

    # METHODS: Behaviours/operations defined inside the class (play_sound_effect, play_music, etc.) to manipulate audio state.
    def play_sound_effect(self, audio_path: str):
        """
        Plays a non-blocking sound effect from the specified file path.

        Args:
            audio_path (str): Path to the sound effect file (e.g., .mp3 or .wav).
        """
        threading.Thread(target=self.__initialise_sound_effect, args=(audio_path,)).start()
    
    def play_music(self, audio_path: str, fade_ms: int):
        """
        Plays infinitely looping music from the specified file path.

        Args:
            audio_path (str): Path to the music file (e.g., .mp3 or .wav).
            fade_ms (int): The period of time (in milliseconds) over which the music will fade up from volume level 0.0 to the volume set by self.set_volume().
        """
        mixer.music.load(audio_path)
        self.set_volume(self.__volume)
        mixer.music.play(-1, fade_ms=fade_ms)
    
    def stop_music(self, fade_ms: int):
        """
        Fades out and stops the music that is currently playing.

        Args:
            fade_ms (int): The period of time (in milliseconds) over which the music will fade out to volume level 0.0.
        """
        mixer.music.fadeout(fade_ms)
        time.sleep(fade_ms / 1000)


# CLASS: Defines a blueprint for the interface_handler object.
class InterfaceMaster:
    """
    Manages visual output using text-based animations and terminal interactions.

    Attributes:
        __flicker_text (str): The text to flicker for flicker mode 1.
        __flicker_text_2 (str): The text to flicker for flicker mode 2.
    """
    # ATTRIBUTES: ENCAPSULATED (private) flicker text (used only inside this class).
    def __init__(self) -> None:
        self.__flicker_text = """Chapter 0: Death
You: Why is everyone gone?
The thunderstorm is getting stronger and stronger.
Lightning strikes are occurring so close to you that they blind you for a split second.
You will need to get to the library as soon as possible."""
        self.__flicker_text_2 = """Chapter 5: The Chase
You: Why is everyone gone?
The thunderstorm is getting stronger and stronger.
Lightning strikes are occurring so close to you that they blind you for a split second.
You will need to get to the library as soon as possible.
You swear something just moved in the trees...
Maybe it was just a bird... except the silhouette looked more like a super tall figure."""
    
    # METHODS: Behaviours/operations defined inside the class (typewrite, clear_console, etc.) to manipulate visual output.
    @staticmethod
    def typewrite(text: str, typing_delay: float=0.05, end_delay: float=1.0):
        """
        Animates text output to simulate real-time typing.

        Args:
            text (str): Text to be animated.
            typing_delay (float): Short delay (in seconds) between each letter that is typed.
            end_delay (float): Pause (in seconds) after fully typing the text.
        """
        for char in text:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(typing_delay)
        time.sleep(end_delay)
        print()
    
    # A utility METHOD that clears previous input memory to be accidentally accounted for before input prompt (cross-platform).
    @staticmethod
    def clear_stdin():
        """
        Clears any unwanted input that might have been typed before the input() prompt.
        """
        if os.name == 'nt':
            while msvcrt.kbhit():
                msvcrt.getch()
        else:
            termios.tcflush(sys.stdin, termios.TCIFLUSH)
    
    @staticmethod
    def clear_console():
        """
        Clears the terminal by simply scrolling down to the point where previous output cannot be seen.
        """
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def flicker(self, mode: int):
        """
        Simulates a flickering effect in the terminal by quickly clearing and printing to the console.

        Args:
            mode (int): The mode (1 of 2) to set the flicker effect to. Each mode displays different text.
        """
        for _ in range(2):
            self.clear_console()
            time.sleep(0.5)
            if mode == 1:
                print(self.__flicker_text)
            else:
                print(self.__flicker_text_2)
            time.sleep(0.1)


# CLASS: Defines a blueprint for the game_handler object.
class GameMaster:
    """
    Handles important in-game events and data.

    Attributes:
        __chapter (int): Current chapter number
    """
    def __init__(self) -> None:
        self.__chapter = 0 # ATTRIBUTE: ENCAPSULATED (private) chapter number (used only inside this class to increment it).
    
    # METHOD: Operation defined inside the GameMaster class to manipulate internal game data and state.
    def increment_chapter(self, chapter_name: str):
        """
        Increments the current chapter number and outputs text that signifies the beginning of a new chapter.

        Args:
            chapter_name (str): Name of the chapter to be displayed.
        """
        interface_handler.clear_console()
        self.__chapter += 1
        audio_handler.play_sound_effect('./assets/sound_effects/dark_whoosh.wav')
        interface_handler.typewrite(f'Chapter {self.__chapter}: {chapter_name}')


# SUPERCLASS: All living and non-living game elements derive from here.
class Entity:
    """
    The superclass of all in-game living or non-living things.

    Attributes:
        __name (str): The name of the entity.
    """
    def __init__(self, name: str) -> None:
        self._name = name # ATTRIBUTE: ENCAPSULATED (protected) entity name (can be accessed by subclasses deriving from this class).


# Object CHILD CLASS INHERITS from Entity (non-living game objects) and adds extra attributes like health, worth, and usability.
class Object(Entity):
    """
    A child class for non-living things inherited from the Entity superclass.

    Attributes:
        _health (int): The amount of 'health' the object has.
        __worth (int): The amount of coins the item is worth.
        __can_use (bool): Whether or not the object can be used by the player to interact with the world.
    """
    def __init__(self, name: str, worth: int, can_use: bool=True) -> None:
        super().__init__(name)
        self._health = 1 # ATTRIBUTE: ENCAPSULATED (protected) health counter (can be accessed by subclasses for specific player items).
        # ATTRIBUTES: ENCAPSULATED (protected) properties that are only manipulated inside this specific class.
        self.__worth = worth
        self.__can_use = can_use
    
    # GETTER METHODS: methods that help retrieve data from private/protected attributes by returning their values without specifically returning variables that point to the exact attribute.
    def get_name(self):
        """
        Returns the name of the object.

        Returns:
            str: The name of the object.
        """
        return self._name

    def get_worth(self):
        """
        Returns how much the object is worth.

        Returns:
            int: How much the object is worth.
        """
        return self.__worth

    def get_health(self):
        """
        Returns how much health the object has.

        Returns:
            int: How much health the object has.
        """
        return self._health
    
    # POLYMORPHIC BASE METHOD: Overriden in subclasses.
    def use(self):
        """
        Base interaction polymorphism method to trigger an effect when used.
        """
        if self.__can_use and self._health > 0:
            interface_handler.typewrite('You use the object.')


# The following tools (Crowbar, DecoyToy, AdrenalineShot, and Flashlight) all INHERIT from Object.
# Demonstrates MULTILEVEL INHERITANCE, for e.g.: Entity --> Object --> Crowbar
class Crowbar(Object):
    """
    The child class of Object for the 'Crowbar' tool to be used by the player.
    """
    def __init__(self, name: str, worth: int, can_use: bool = True) -> None:
        super().__init__(name, worth, can_use)
        self._health = 2
    
    # OVERRIDES the base use() method from the Object class to add specific behaviour.
    def use(self):
        """
        Triggers an effect for the crowbar being used.
        """
        interface_handler.typewrite('You swing the crowbar...')
        if self._health > 0:
            self._health -= 1
        else:
            self._health -= 1
            interface_handler.typewrite('... but it snaps in half!', end_delay=1.5)
            interface_handler.typewrite('The crowbar is broken.')
            player.remove_item_from_inventory('Crowbar')

class DecoyToy(Object):
    """
    The child class of Object for the 'Decoy Toy' tool to be used by the player.
    """
    def __init__(self, name: str, worth: int, can_use: bool = True) -> None:
        super().__init__(name, worth, can_use)
    
    # OVERRIDES the base use() method from the Object class to add specific behaviour.
    def use(self):
        """
        Triggers an effect for the decoy toy being used.
        """
        interface_handler.typewrite('You chuck the decoy toy to lure the monster away.')
        self._health -= 1
        player.remove_item_from_inventory('Decoy Toy')

class AdrenalineShot(Object):
    """
    The child class of Object for the 'Adrenaline Shot' tool to be used by the player.
    """
    def __init__(self, name: str, worth: int, can_use: bool = True) -> None:
        super().__init__(name, worth, can_use)
    
    # OVERRIDES the base use() method from the Object class to add specific behaviour.
    def use(self):
        """
        Triggers an effect for the adrenaline shot being used.
        """
        interface_handler.typewrite('You inject the adrenaline shot into your arm.')
        player.update_stat('energy', 20)
        self._health -= 1
        player.remove_item_from_inventory('Adrenaline Shot')

class Flashlight(Object):
    """
    The child class of Object for the 'Flashlight' tool to be used by the player.
    """
    def __init__(self, name: str, worth: int, can_use: bool = True) -> None:
        super().__init__(name, worth, can_use)
    
    # OVERRIDES the base use() method from the Object class to add specific behaviour.
    def use(self):
        """
        Triggers an effect for the flashlight being used.
        """
        interface_handler.typewrite('You turn on the flashlight...')
        if self._health > 0:
            self._health -= 1
            interface_handler.typewrite('You can now see everything clearly.')
        else:
            interface_handler.typewrite('... but it is out of battery!', end_delay=1.5)
            interface_handler.typewrite('You chuck the flashlight away.')
            player.remove_item_from_inventory('Flashlight')


# Character CHILD CLASS INHERITS from Entity (living game objects) and adds extra behaviour like speaking.
class Character(Entity):
    """
    A child class for living things inherited from the Entity superclass.
    """
    def __init__(self, name: str) -> None:
        super().__init__(name)
    
    # METHOD: Operation defined inside the Character class to add the ability of living game elements to speak.
    def speak(self, to_speak: str):
        """
        Makes the character say something.

        Args:
            to_speak (str): The dialogue to be spoken.
        """
        interface_handler.typewrite(f'{self._name}: {to_speak}')


# NPC CHILD CLASS INHERITS from Character without adding any distinct properties/behaviours.
# Only purpose is to serve as a differentiator from the player itself to non-player characters.
class NPC(Character):
    """
    A child class for non-player characters inherited from the Character class.
    """
    def __init__(self, name: str) -> None:
        super().__init__(name)


# Player CHILD CLASS INHERITS from the Character class.
class Player(Character):
    """
    A child class for the main player inherited from the Character class.

    Attributes:
        __inventory (list): The stuff that player possesses.
        __stats (dict): All the stats the player has.
    """
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.__inventory = [] # ATTRIBUTE: ENCAPSULATED (private) list of OBJECTS from instances of the 'Object' class.
        # ATTRIBUTE: ENCAPSULATED (private) dictionary of player stats with OBJECTS of the Stat class.
        self.__stats = {
            'energy': Stat('energy', 100),
            'mood': Stat('mood', 100),
            'coins': Stat('coins', 0)
        }
    
    # PUBLIC METHODS: Behaviours/operations defined inside the class (update_stat, obtain, etc.) to allow methods outside this class to manipulate everything related to the player and their stats + items.
    def check_inventory(self):
        """
        Displays the stuff the player currently has.
        """
        interface_handler.typewrite("Here's the stuff you have in your bag:", typing_delay=0.02)
        if self.__inventory:
            for i, item in enumerate(self.__inventory):
                interface_handler.typewrite(f'{i + 1}: {item.get_name()}', end_delay=0.1)
        else:
            interface_handler.typewrite('Nothing :(', end_delay=2.0)
    
    # GETTER METHOD: method that helps retrieve data from private/protected attributes by returning their values without specifically returning variables that point to the exact attribute.
    def get_inventory(self):
        """
        Returns the current player inventory list.

        Returns:
            list: The player's inventory.
        """
        return self.__inventory
    
    # MUTATOR METHOD: method that helps alter data in private/protected attributes without directly accessing it.
    def remove_item_from_inventory(self, object: str):
        """
        Removes an item from the player's inventory.

        Args:
            object (str): The name of the item to remove.
        """
        for item in self.__inventory:
            if item.get_name() == object:
                self.__inventory.remove(item)
                break
        self.check_inventory()
    
    def trade_item(self, object: str):
        """
        Trades an item from the player's inventory for coins.

        Args:
            object (str): The name of the item to trade.
        """
        for item in self.__inventory:
            if item.get_name() == object:
                item_worth = item.get_worth()
                self.update_stat('coins', item_worth)
                self.__inventory.remove(item)
                break
    
    def update_stat(self, stat: str, change: int):
        """
        Updates one of the player stats.

        Args:
            stat (str): The player stat to update.
            change (int): The change (final - initial) in value to apply to the stat.
        """
        target_stat = self.__stats.get(stat.lower())
        assert target_stat is not None
        name, value = target_stat.get()
        if change >= 0:
            interface_handler.typewrite(f'+{change} {name}', typing_delay=0.02)
        else:
            interface_handler.typewrite(f'{change} {name}', typing_delay=0.02)
        interface_handler.typewrite(f'You had: {value} {name}', typing_delay=0.02)
        target_stat.update(change)
        _, new_val = target_stat.get()
        interface_handler.typewrite(f'You have: {new_val} {name}', typing_delay=0.02)
    
    # GETTER METHOD: a getter method that calls yet ANOTHER getter method to retrieve private attributes without the need of directly accessing the 'Stat' object.
    # Thus, the Stat object is only ever accessed directly from the Player class itself.
    def get_stat(self, stat: str):
        """
        Returns one of the player stats.

        Args:
            stat (str): The stat to return.

        Returns:
            tuple: The name of the stat and its value.
        """
        target_stat = self.__stats.get(stat.lower())
        assert target_stat is not None
        return target_stat.get()
    
    # METHOD that adds OBJECTS of the 'Object' class to the PRIVATE inventory attribute — example of OBJECT MANIPULATION.
    def obtain(self, item: Object):
        """
        Adds an item to the player's inventory and then displays all the stuff the player has.

        Args:
            item (Object): The item to add to the inventory.
        """
        self.__inventory.append(item)
        self.check_inventory()


# Simple CLASS to ENCAPSULATE a single player stat (e.g.: energy)
class Stat:
    """
    Used to represent player-specific attributes like energy, coins, or mood, and provides utility methods to update and retrieve their values.

    Args:
        name (str): The name of the player stat.
        value (int): The initial value to set the player stat to.
    """
    # ATTRIBUTES: ENCAPSULATED (private) data (name + value) specific to this player stat.
    def __init__(self, name: str, value: int) -> None:
        self.__name = name
        self.__value = value
    
    # SETTER METHOD: method that helps change data in private/protected attributes through public methods without the need of directly accessing those attributes.
    def update(self, delta: int):
        """
        Updates the individual player stat by adding a delta.

        Args:
            delta (int): The change (final - initial) in value to apply to the player stat.
        """
        self.__value += delta
    
    # GETTER METHOD: another getter method that returns two attributes at once in a tuple.
    # It is up to the getter whether or not they need both the attributes that are returned (an _ as a variable name means that specific attribute is not needed.)
    def get(self):
        """
        Returns the name of the player stat and its current value.

        Returns:
            str: The name of the player stat.
            int: The current value of the player stat.
        """
        return (self.__name, self.__value)


# Room SUPERCLASS for all locations (supports polymorphic interaction and minigames.)
class Room:
    """
    The superclass for all in-game rooms that the player will enter.

    Attributes:
        _name (str): The name of the room.
        _description (str): The description of the room that the player will see.
        _anomaly (str): A strange event that occurs in the room after the player leaves it.
    """
    def __init__(self, name: str, description: str, anomaly: str) -> None:
        # ATTRIBUTES: ENCAPSULATED (protected) data (name, description, and anomaly) accessible only by the superclass and its subclasses.
        self._name = name
        self._description = description
        self._anomaly = anomaly
    
    # A utility method INHERITED (and not overriden) by each defined room to give an informative message.
    def enter(self):
        """
        Displays a basic message indicating that the player has entered the room.
        """
        audio_handler.play_sound_effect('./assets/sound_effects/door.wav')
        interface_handler.typewrite(f'\nYou have entered {self._name}.', end_delay=2.0)
        interface_handler.typewrite(self._description, end_delay=3.0)
    
    # POLYMORPHIC BASE METHOD: Overriden in subclasses.
    def interact(self):
        """
        Base interaction polymorphism method for the room (to be overriden).
        """
        interface_handler.typewrite("There's nothing to do here.")
    
    # A PROTECTED + POLYMORPHIC METHOD that is only ever overriden and called in the specific inheriting subclass itself.
    def _minigame(self):
        """
        Base minigame polymorphism method for the room (to be overriden).
        """
        interface_handler.typewrite('No games here :(')
    
    # Another such utility METHOD
    def exit(self):
        """
        Displays a basic message indicating that the player has exited the room.
        """
        audio_handler.play_sound_effect('./assets/sound_effects/door.wav')
        interface_handler.typewrite(f'\nYou have exited {self._name}.', end_delay=2.0)
        interface_handler.typewrite(self._anomaly, end_delay=3.0)


# SUBCLASS of the Room superclass.
class MathClass(Room):
    """
    The child class for the math class in chapter two.
    """
    def __init__(self) -> None:
        super().__init__('J1.17 — Math Class',
                         'Desks are empty. The light flickers. On the board is a half-erased equation. It reads something like dV/dt = dl/dt * w * h... = 0.',
                         'As you leave, the flickering light in the classroom turns off. It has now said farewell to its last visitor.'
                         ) # Sets the value of specific protected attributes through PARAMETERS,
    
    # OVERRIDES the POLYMORPHIC base method with specific behaviours.
    def interact(self):
        """
        Interacts with the math class and transitions the player into a minigame.
        """
        interface_handler.typewrite('You walk around the room just for fun.', end_delay=2.0)
        interface_handler.typewrite('A crumpled worksheet lies on the front desk...', end_delay=1.5)
        interface_handler.typewrite("It's a math puzzle!")
        self._minigame()
    
    # Demonstrates POLYMORPHIC behaviour by adding custom minigame logic for this room.
    def _minigame(self):
        """
        Presents a minigame for the math class that either rewards or punishes the player.
        """
        # A simple math riddle that rewards a player if they solve it correctly, otherwise they are imposed with a mood penalty.
        interface_handler.typewrite('\nSolve this riddle to unlock a secret.', end_delay=1.5)
        interface_handler.typewrite('You only have one attempt for this question.')
        interface_handler.typewrite('What is half of two plus two?')

        interface_handler.clear_stdin()
        answer = input('> ')
        if answer == '3':
            interface_handler.typewrite('You solved it. A hidden drawer opens.', end_delay=2.0)
            # Dynamically generates a usable item and adds it to player's inventory.
            key = Object('Strange Key', 25, can_use=True)
            player.obtain(key)
        else:
            interface_handler.typewrite('The paper vanishes in your hands. You failed to unlock its secret.')
            interface_handler.typewrite('You probably forgot BODMAS existed...', end_delay=2.0)
            player.update_stat('mood', -30)

# SUBCLASS of the Room superclass.
class BasketballCourt(Room):
    """
    The child class for the basketball court in chapter three.
    """
    def __init__(self) -> None:
        super().__init__('The Basketball Courts',
                         'There are some basketballs lying around the court as if a couple of unfinished games were abruptly ended. The wind pushes one of them around and flings it, nearly hitting your face.',
                         'After walking a few metres away from the basketball courts, a strange shadow appears in the courts. It waves you goodbye.'
                         )
    
    # OVERRIDES the POLYMORPHIC base method with specific behaviours.
    def interact(self):
        """
        Interacts with the basketball courts and transitions the player into a minigame.
        """
        interface_handler.typewrite('You approach one of the basketballs to shoot a hoop with it.', end_delay=2.0)
        interface_handler.typewrite('As the ball gets closer to your sight, you notice something weird about it.', end_delay=1.5)
        player.speak('The ball is... moving?')
        interface_handler.typewrite('You get chills.', end_delay=2.5)
        interface_handler.typewrite('Suddenly, you notice a strange glow inside the basketball hoop above you.')

        unknown = NPC('???')
        unknown.speak('Hey!')
        interface_handler.typewrite('Your heart jumps.', end_delay=3.0)
        player.speak('Who are you?!')
        unknown.speak("Don't worry about it. I just want you to reward you with something if you shoot a hoop successfully.")
        player.speak('What happens if I fail...?')
        unknown.speak("Oh. All you need to know is that it won't be fun if you fail. But... it will be VERY FUN if you succeed!")
        self._minigame()
    
    # Demonstrates POLYMORPHIC behaviour by adding custom minigame logic for this room.
    def _minigame(self):
        """
        Presents a minigame in the basketball courts that will be played by the player.
        """
        # Allows the player to make a choice in whether or not they accept the challenge. The minigame is immediately ended if they choose not to play it.
        options = ['y', 'n']
        keep_asking = True
        while keep_asking:
            interface_handler.typewrite("Do you accept the challenge? [y/n]", typing_delay=0.01)
            interface_handler.clear_stdin()
            challenge_accepted = input('> ').lower()
            while challenge_accepted not in options:
                interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
                interface_handler.clear_stdin()
                challenge_accepted = input('> ').lower()
            if challenge_accepted == 'n':
                # Player declines the challenge — slight penalty applied.
                interface_handler.typewrite("\nThe challenge seems too much of a risk for you, and you turn back.")
                player.update_stat('mood', -20)
                keep_asking = False
            elif challenge_accepted == 'y':
                energy_requirement = -30
                interface_handler.typewrite('Great! Get ready to successfully shoot that basketball into the hoop!', end_delay=2.0)
                current_inventory = player.get_inventory()
                has_wood = False
                for item in current_inventory:
                    if item.get_name() == 'Wood':
                        has_wood = True
                if has_wood:
                    # Conditional logic: allows player to reduce energy cost from playing the minigame by sacrificing an item from their inventory.
                    interface_handler.typewrite('Wait! You have some wood lying around inside your bag.', end_delay=1.5)
                    interface_handler.typewrite('To make the job of shooting the hoop easier, you can utilise the wood and your carpentry skills to quickly build a structure and lift yourself up.')
                    interface_handler.typewrite('Or... you can save the wood for later.', end_delay=2.0)
                    keep_asking_2 = True
                    while keep_asking_2:
                        interface_handler.typewrite('Do you want to use the wood? [y/n]', typing_delay=0.01)
                        interface_handler.clear_stdin()
                        use_wood = input('> ').lower()
                        while use_wood not in options:
                            interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
                            interface_handler.clear_stdin()
                            use_wood = input('> ').lower()
                        if use_wood == 'y':
                            interface_handler.typewrite('\nYou swiftly use the wood to make a small structure that resembles a stool.', end_delay=2.0)
                            player.remove_item_from_inventory('Wood')
                            energy_requirement = -15
                            keep_asking_2 = False
                        elif use_wood == 'n':
                            interface_handler.typewrite('Confident in your basketball skills, you get ready to shoot without any external help.', end_delay=2.0)
                            keep_asking_2 = False
                interface_handler.typewrite('\nAlright, it is now time to shoot!', end_delay=3.0)
                is_successful = random.randint(0, 1)

                if is_successful:
                    interface_handler.typewrite('You successfully shoot the hoop. Great job!', end_delay=2.0)
                    player.update_stat('energy', energy_requirement) # Encapsulated stat object is updated using public interface — ABSTRACTION in action.
                    interface_handler.typewrite('A hidden wall appears.', end_delay=2.0)
                    interface_handler.typewrite("It reveals a locked door.")
                    interface_handler.typewrite('It needs a key to be opened, which you may or may not have.', end_delay=3.0)

                    current_inventory = player.get_inventory()
                    has_key = False
                    for item in current_inventory:
                        if item.get_name() == 'Strange Key':
                            has_key = True
                    if has_key:
                        interface_handler.typewrite("You have the key!", end_delay=2.0)
                        interface_handler.typewrite('You use it to open the door.')
                        player.remove_item_from_inventory('Strange Key')
                        interface_handler.typewrite('\nIt reveals a room with some gold coins!', end_delay=2.0)
                        player.update_stat('coins', 50)
                    else:
                        interface_handler.typewrite("You don't have the key for it. I guess you won't be able to open the door now.")
                else:
                    interface_handler.typewrite('You miss the hoop. Aww, man!')
                    player.update_stat('energy', energy_requirement)
                keep_asking = False


# STATIC CLASS: a class that primarily contains static methods.
# This class acts as a container for methods that dictate the chronological order of events in the game.
class Game:
    """
    Dictates the chronological order of events in the game.
    """
    def __init__(self) -> None:
        pass

    # STATIC METHODS: this class consists entirely of methods that does not manipulate or access any attributes/methods from this class.
    @staticmethod
    def intro():
        """
        Presents a cinematic intro for the game.
        """
        print()
        audio_handler.play_sound_effect('./assets/sound_effects/dark_whoosh.wav')
        interface_handler.typewrite('Best experienced with headphones.\n-----------------------------------', 0.015)
        audio_handler.play_sound_effect('./assets/sound_effects/typewriter.wav')
        interface_handler.typewrite('\nAnsh Thaker presents...', end_delay=2.0)
        audio_handler.play_sound_effect('./assets/sound_effects/cinematic_intro_transition.wav')
        interface_handler.typewrite('\nThe Bell Never Rang', end_delay=4.0)
    
    @staticmethod
    def chapter_one():
        """
        Starts the first chapter of the game.
        """
        # Presents the initial world-building story.
        audio_handler.play_music('./assets/music/rain.mp3', 2500)
        game_handler.increment_chapter('Silence in the Oval')

        audio_handler.play_sound_effect('./assets/sound_effects/clock_tick.wav')
        interface_handler.typewrite('\nTwo hours ago\n---------------------\n', end_delay=3.0)

        joel = NPC('Joel')
        joel.speak("It's too late.")
        joel.speak("The bell should've rung by now. I'm heading to class.")

        player.speak('I will stay behind.')
        interface_handler.typewrite('The grass on the oval bends gently in the rain. It is a dark afternoon.')
        interface_handler.typewrite("It's just you and your soccer ball in the entirety of the oval now.")
        interface_handler.typewrite("You kick it around for a little longer — but the bell never rings. Lunch is infinitely long today.")
        interface_handler.typewrite('Minutes pass.', end_delay=2.0)
        interface_handler.typewrite('A strange unease creeps in.')

        interface_handler.typewrite('\nNow\n------------\n', end_delay=3.0)
        player.speak("I think it's time to go back now. Maybe I missed the bell... I am definitely receiving a detention today...")
        interface_handler.typewrite('You head towards the backgate.', end_delay=2.0)

        interface_handler.typewrite("Suddenly, you notice there's something blocking the gate.", end_delay=2.0)
        interface_handler.typewrite("It's a small log.")
        interface_handler.typewrite("You'll need something to break it.")
        interface_handler.typewrite("To check what you have in your bag, you can press 'c'.")
        
        # Introduces the player to the inventory game mechanic.
        interface_handler.clear_stdin()
        check_inventory = input('> ')
        while check_inventory.lower() != 'c':
            interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
            interface_handler.clear_stdin()
            check_inventory = input('> ')
        player.check_inventory()

        interface_handler.typewrite("\nLooks like you'll just have to use your strength to lift the log.", end_delay=2.0)
        interface_handler.typewrite('You do exactly that and chuck the log away into the bushes.')
        player.update_stat('energy', -10)

        player.speak("There's some leftover wood that scraped off from the log...")
        player.speak('Should I collect it?')
        player.speak("I'll have to store it in my bag, making it heavier. At the same time, though, it could render useful in this eerie afternoon.")

        # Allows the player to choose what they do through branching choices — each have a different consequence on their stats/the items they own.
        interface_handler.typewrite('\nDo you want to collect some wood? [y/n]')
        options = ['y', 'yes', 'n', 'no']
        interface_handler.clear_stdin()
        collect_wood = input('> ').lower()
        while collect_wood not in options:
            interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
            interface_handler.clear_stdin()
            collect_wood = input('> ').lower()
        if collect_wood == 'y' or collect_wood == 'yes':
            wood = Object('Wood', 15, False)
            interface_handler.typewrite('\nYou carefully pick some pieces of wood from the ground and place them in your bag.')
            player.obtain(wood)
            interface_handler.typewrite('\nYour bag feels quite heavy now.', end_delay=2.0)
            player.update_stat('energy', -15)

        interface_handler.typewrite('\nRemembering you have math class right now, you quickly head towards J1.17.')
        interface_handler.typewrite('Oddly enough, the rest of the J block classes are empty and locked.', end_delay=1.5)
        interface_handler.typewrite('Even more surprisingly, your class is also empty but not locked.')
        interface_handler.typewrite("It's the only classroom with its light on...")

        player.speak("Maybe school finished early? It's raining quite heavily and I can hear a thunderstorm brewing at a distance.")
        player.speak('Whatever, I will just wait inside the classroom for a teacher to come. I have a lot of homework to submit for math anyway.')

        audio_handler.stop_music(2500)
    
    @staticmethod
    def chapter_two():
        """
        Starts the second chapter of the game.
        """
        audio_handler.play_music('./assets/music/curious_light.mp3', 2500)
        game_handler.increment_chapter('Lonely Math Class')
        
        # An OBJECT for the MathClass room is defined here.
        math_class = MathClass()
        math_class.enter()

        player.speak('I feel bored already.')
        player.speak("I don't feel like doing homework in this rainy afternoon.")

        # Allows the player to obtain a recap of what items they own. Examining the room is an eventual compulsory choice to make.
        options = ['c', 'e']
        keep_asking = True
        while keep_asking:
            interface_handler.typewrite("What do you want to do? (check inventory [c] or examine the room [e])", typing_delay=0.01)
            interface_handler.clear_stdin()
            what_to_do = input('> ').lower()
            while what_to_do not in options:
                interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
                interface_handler.clear_stdin()
                what_to_do = input('> ').lower()
            if what_to_do == 'c':
                player.check_inventory()
            elif what_to_do == 'e':
                keep_asking = False
        
        # Interacting with the math class will eventually culminate in a minigame dedicated to that room.
        math_class.interact()

        interface_handler.typewrite('\nThe fact that the teacher has still not come sends a chill down your spine.', end_delay=2.0)
        interface_handler.typewrite("It seems like you're the only one in J block right now...\n")
        player.speak('Maybe I should go to the basketball courts...?')
        player.speak('Joel must be there. He would love any opportunity to play some basketball.')

        math_class.exit()
        audio_handler.stop_music(2500)
    
    @staticmethod
    def chapter_three():
        """
        Starts the third chapter of the game.
        """
        audio_handler.play_music('./assets/music/jingle.mp3', 2500)
        game_handler.increment_chapter('The Basketball')

        interface_handler.typewrite('The rain is getting heavier, and the thunder crashes with a delayed but loud bang.', end_delay=2.0)
        interface_handler.typewrite('You arrive at the basketball courts...')
        interface_handler.typewrite('To your surprise, Joel is not there.', end_delay=1.5)
        interface_handler.typewrite("Forget Joel, no one's there and the gate is half-closed.")

        player.speak('I guess I can seek shelter under the roof of the courts and perhaps shoot some hoops until I see a soul walk by.')
        # An OBJECT for the BasketballCourt room is defined here.
        basketball_courts = BasketballCourt()
        basketball_courts.enter()

        player.speak('Why is there absolutely no one around...?')
        player.speak('But I still feel like I am being watched by something... or someone.')
        player.speak('Hello? Is someone there?')

        interface_handler.typewrite('\nYou get tired of waiting for an answer.')

        # Allows the player to obtain a recap of what items they own. Examining the room is an eventual compulsory choice to make.
        options = ['c', 'e']
        keep_asking = True
        while keep_asking:
            interface_handler.typewrite("What do you want to do? (check inventory [c] or examine the courts [e])", typing_delay=0.01)
            interface_handler.clear_stdin()
            what_to_do = input('> ').lower()
            while what_to_do not in options:
                interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
                interface_handler.clear_stdin()
                what_to_do = input('> ').lower()
            if what_to_do == 'c':
                player.check_inventory()
            elif what_to_do == 'e':
                keep_asking = False
        
        # Interacting with the basketball courts will eventually culminate in a minigame dedicated to that room.
        basketball_courts.interact()

        interface_handler.typewrite('\nThe glow suddenly disappears, and you are once again the only one in the basketball courts.', end_delay=2.0)
        interface_handler.typewrite("Maybe it's time to go and look for people somewhere else now.")

        basketball_courts.exit()
        audio_handler.stop_music(2500)
    
    @staticmethod
    def chapter_four():
        """
        Starts the fourth chapter of the game.
        """
        # The following employ additional sound effects for an even more immersively tense experience.
        audio_handler.play_music('./assets/music/unhinged_2.mp3', 2500)
        game_handler.increment_chapter('The Merchant')
        audio_handler.play_sound_effect('./assets/sound_effects/wind.wav')

        interface_handler.typewrite('The atmosphere grows darker and the wind intensifies.', end_delay=2.0)
        audio_handler.play_sound_effect('./assets/sound_effects/thunder.wav')
        interface_handler.typewrite('The thunder rolls louder in the background.', end_delay=2.0)

        player.speak("Maybe I should go to the library, some students and teachers may be taking shelter there.")
        player.speak('Joel might be there too, perhaps working on his software engineering assignment.')

        interface_handler.typewrite('As you walk along D block, a shiny object catches your attention.', end_delay=2.5)
        interface_handler.typewrite('You brisk-walk towards it.', end_delay=1.5)
        interface_handler.typewrite("It is a bunch of coins which were probably dropped by someone... as if they were running away from something...?", end_delay=3.0)
        audio_handler.play_sound_effect('./assets/sound_effects/thunder.wav')
        player.update_stat('coins', 20)

        interface_handler.typewrite('\nYou continue walking.', end_delay=2.0)
        merchant = NPC('Merchant')
        merchant.speak('Psst!')
        player.speak("Who is it?")
        merchant.speak('Behind you!')
        interface_handler.typewrite('You turn behind.')
        merchant.speak('You look like someone who could use a few... items.')
        player.speak('What do you mean?')
        merchant.speak('I mean business! You give me some money, I give you some useful items!')
        player.speak('What would I even need in school?')
        merchant.speak("Oh. Don't worry about it. All I will tell you is that you REALLY need some weapon-*ahem* I mean tools.")
        player.speak("What if I don't have much money?")
        merchant.speak("That's no problem, if you have existing stuff with you, I can trade them and give you some coins. You can then use these coins to purchase some stuff from me!")
        
        # Allows the player to trade everything they own in exchange for coins.
        interface_handler.typewrite('You look through your bag to see if you have anything to trade.')
        player.check_inventory()
        current_inventory = player.get_inventory().copy()
        if current_inventory:
            for item in current_inventory:
                interface_handler.typewrite(f'You trade {item.get_name()}.')
                player.trade_item(item.get_name())
        else:
            player.speak("I don't have anything to trade.")
            merchant.speak("That's fine, I sell cheap stuff too.")
        
        # A looping prompt that allows the player to buy items from the Merchant until they choose to say farewell.
        merchant.speak("""Alright then, here's the stuff I currently sell:
1. Crowbar - 20 coins
2. Decoy Toy - 30 coins
3. Adrenaline Shot - 15 coins
4. Flashlight - 25 coins""")
        keep_asking = True
        already_bought = []
        while keep_asking:
            interface_handler.typewrite('What do you want to buy? [1/2/3/4] or say goodbye to the merchant [b]', typing_delay=0.01)
            interface_handler.clear_stdin()
            to_buy = input('> ').lower()
            if to_buy not in already_bought:
                if to_buy == '1':
                    _, coins = player.get_stat('coins')
                    if coins >= 20:
                        crowbar = Crowbar('Crowbar', 20)
                        player.obtain(crowbar)
                        player.update_stat('coins', -20)
                        already_bought.append('1')
                    else:
                        interface_handler.typewrite("You don't have enough coins to buy that item.", typing_delay=0.01)
                elif to_buy == '2':
                    _, coins = player.get_stat('coins')
                    if coins >= 30:
                        decoy_toy = DecoyToy('Decoy Toy', 30)
                        player.obtain(decoy_toy)
                        player.update_stat('coins', -30)
                        already_bought.append('2')
                    else:
                        interface_handler.typewrite("You don't have enough coins to buy that item.", typing_delay=0.01)
                elif to_buy == '3':
                    _, coins = player.get_stat('coins')
                    if coins >= 15:
                        adrenaline_shot = AdrenalineShot('Adrenaline Shot', 15)
                        player.obtain(adrenaline_shot)
                        player.update_stat('coins', -15)
                        already_bought.append('3')
                    else:
                        interface_handler.typewrite("You don't have enough coins to buy that item.", typing_delay=0.01)
                elif to_buy == '4':
                    _, coins = player.get_stat('coins')
                    if coins >= 25:
                        flashlight = Flashlight('Flashlight', 25)
                        player.obtain(flashlight)
                        player.update_stat('coins', -25)
                        already_bought.append('4')
                    else:
                        interface_handler.typewrite("You don't have enough coins to buy that item.", typing_delay=0.01)
                elif to_buy == 'b':
                    keep_asking = False
                else:
                    interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
            else:
                interface_handler.typewrite('You already bought that.', typing_delay=0.01)
        
        interface_handler.typewrite('\nThe merchant disappears.', end_delay=2.0)
        interface_handler.typewrite('You wonder what you will ever use the stuff he was selling for...', end_delay=2.0)

        audio_handler.stop_music(2500)
    
    @staticmethod
    def chapter_five():
        """
        Starts the fifth chapter of the game.
        """
        audio_handler.set_volume(0.5)
        audio_handler.play_music('./assets/music/rain.mp3', 2500)
        game_handler.increment_chapter('The Chase')
        audio_handler.play_sound_effect('./assets/sound_effects/thunder.wav')

        # The following incorporates flickering effects for an eerie + serious atmosphere building.
        player.speak('Why is everyone gone?')
        interface_handler.typewrite("The thunderstorm is getting stronger and stronger.", end_delay=2.0)
        interface_handler.typewrite('Lightning strikes are occurring so close to you that they blind you for a split second.')
        interface_handler.typewrite('You will need to get to the library as soon as possible.', end_delay=2.5)
        
        audio_handler.play_sound_effect('./assets/sound_effects/thunder_2.wav')
        interface_handler.flicker(1)

        interface_handler.typewrite('You swear something just moved in the trees...', end_delay=2.5)
        interface_handler.typewrite('Maybe it was just a bird... except the silhouette looked more like a super tall figure.', end_delay=1.5)

        audio_handler.play_sound_effect('./assets/sound_effects/thunder_2.wav')
        interface_handler.flicker(2)

        interface_handler.typewrite('You see it again...', end_delay=2.0)
        interface_handler.typewrite('You are convinced someone is there.', end_delay=1.5)

        # A change in music that is currently playing to match the chaos that is ensued here.
        audio_handler.stop_music(1000)
        audio_handler.set_volume(0.75)
        audio_handler.play_music('./assets/music/here_i_come.mp3', 1500)

        # Additional sound effects of the monster are played here.
        interface_handler.typewrite('You rub your eyes.', end_delay=3.0)
        audio_handler.play_sound_effect('./assets/sound_effects/monster/roar_1.wav')
        interface_handler.typewrite('\nAs you open your eyes again, you notice someone towering over your head... IS THAT A MONSTER?!?!', end_delay=2.0)
        audio_handler.play_sound_effect('./assets/sound_effects/monster/roar_2.wav')
        interface_handler.typewrite('You quickly step back.', end_delay=2.0)

        player.update_stat('mood', -30)

        # A looping player prompt to either stand their ground against the monster or run for their life. The player will either successfully defeat the monster or end up running if there is nothing they can do anymore.
        options = ['r', 's']
        keep_asking = True
        while keep_asking:
            interface_handler.typewrite("""\nDo you:
[r] Run for your life
[s] Stand your ground and use one of your tools""", typing_delay=0.01)
            interface_handler.clear_stdin()
            run_or_stand = input('> ').lower()
            while run_or_stand not in options:
                interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
                interface_handler.clear_stdin()
                run_or_stand = input('> ').lower()
            audio_handler.play_sound_effect('./assets/sound_effects/monster/roar_3.wav')
            if run_or_stand == 'r':
                interface_handler.typewrite('You cannot stand the monster, so you bolt away.', end_delay=2.0)
                keep_asking = False
            elif run_or_stand == 's':
                interface_handler.typewrite('You are no coward.', end_delay=1.5)
                current_inventory = player.get_inventory()
                weapons = []
                objects = []
                for item in current_inventory:
                    if item.get_name() == 'Crowbar':
                        weapons.append('Crowbar')
                        objects.append(item)
                    elif item.get_name() == 'Decoy Toy':
                        weapons.append('Decoy Toy')
                        objects.append(item)
                
                if 'Crowbar' in weapons and 'Decoy Toy' in weapons:
                    interface_handler.typewrite('You can either use your decoy toy to lure the monster away or use your crowbar to attack it.')
                    options_2 = ['d', 'c']
                    keep_asking_2 = True
                    
                    while keep_asking_2:
                        interface_handler.typewrite("""Do you:
[d] Use your decoy toy
[c] Use your crowbar""", typing_delay=0.01)
                        interface_handler.clear_stdin()
                        crowbar_or_decoy_toy = input('> ').lower()
                        while crowbar_or_decoy_toy not in options_2:
                            interface_handler.typewrite('Please enter a valid option.', typing_delay=0.01)
                            interface_handler.clear_stdin()
                            crowbar_or_decoy_toy = input('> ').lower()
                        if crowbar_or_decoy_toy == 'c':
                            keep_asking_2 = False
                            for object in objects:
                                if object.get_name() == 'Crowbar':
                                    object.use()
                                    if object.get_health() >= 0:
                                        # Has a 1 in 3 chance to hit the monster.
                                        result = random.randint(0, 2)
                                        if not result:
                                            interface_handler.typewrite('The crowbar hits the monster.')
                                            interface_handler.typewrite('The monster screams and disappears.', end_delay=2.0)
                                            interface_handler.typewrite('It also dropped some coins!')
                                            player.update_stat('coins', 100)
                                            keep_asking = False
                                        else:
                                            interface_handler.typewrite('The monster dodges the attack, it is even more angry now.')
                                    break
                        elif crowbar_or_decoy_toy == 'd':
                            keep_asking_2 = False
                            for object in objects:
                                if object.get_name() == 'Decoy Toy':
                                    object.use()
                                    # Has a 50-50 chance to successfully lure the monster away.
                                    result = random.randint(0, 1)
                                    if not result:
                                        interface_handler.typewrite('The monster bolts towards the toy.')
                                        interface_handler.typewrite('It also dropped some coins!')
                                        player.update_stat('coins', 100)
                                        keep_asking = False
                                    else:
                                        interface_handler.typewrite('The monster just looks at the toy and does nothing. It is even more angry now.')
                                    break
                elif 'Crowbar' in weapons:
                    for object in objects:
                        if object.get_name() == 'Crowbar':
                            object.use()
                            if object.get_health() >= 0:
                                result = random.randint(0, 2)
                                if not result:
                                    interface_handler.typewrite('The crowbar hits the monster.')
                                    interface_handler.typewrite('The monster screams and disappears.', end_delay=2.0)
                                    interface_handler.typewrite('It also dropped some coins!')
                                    player.update_stat('coins', 100)
                                    keep_asking = False
                                else:
                                    interface_handler.typewrite('The monster dodges the attack, it is even more angry now.')
                            break
                elif 'Decoy Toy' in weapons:
                    for object in objects:
                        if object.get_name() == 'Decoy Toy':
                            object.use()
                            result = random.randint(0, 1)
                            if not result:
                                interface_handler.typewrite('The monster bolts towards the toy.')
                                interface_handler.typewrite('It also dropped some coins!')
                                player.update_stat('coins', 100)
                                keep_asking = False
                            else:
                                interface_handler.typewrite('The monster just looks at the toy and does nothing. It is even more angry now.')
                            break
                else:
                    interface_handler.typewrite("You don't have anything to fight the monster with.")
        
        # A change in music again to signify the end of chaos.
        audio_handler.stop_music(2500)
        audio_handler.set_volume(1.0)
        audio_handler.play_music('./assets/music/rain.mp3', 2500)
        
        interface_handler.typewrite('\nYou quickly run from the serpentine wall towards the entrance of the library.', end_delay=1.5)
        interface_handler.typewrite('That whole monster thing was tiring.', end_delay=2.0)
        player.update_stat('energy', -30) # The monster chase imposes an inevitable penalty to player energy.

        # The player can make use of their adrenaline shot providing they bought it to regain some energy.
        current_inventory = player.get_inventory()
        adrenaline_shot = None
        for item in current_inventory:
            if item.get_name() == 'Adrenaline Shot':
                adrenaline_shot = item
        
        if adrenaline_shot:
            adrenaline_shot.use()

        audio_handler.stop_music(2500)
    
    @staticmethod
    def chapter_six():
        """
        Starts the sixth chapter of the game.
        """
        audio_handler.set_volume(1.0)
        audio_handler.play_music('./assets/music/unhinged.mp3', 2500)
        game_handler.increment_chapter('The Library')

        interface_handler.typewrite('The doors of the library are closed.', end_delay=2.0)
        interface_handler.typewrite('But as soon as you push them they open with a force more than what you applied.', end_delay=2.0)
        
        player.speak('What? There are no bags here?')
        player.speak('That means no one is in the library. Then where is everyone?')
        interface_handler.typewrite('\nAs you put down your bag, a thought strikes your mind.')
        interface_handler.typewrite('You take your bag with you, after all, what is the point of putting it here if there is no one in the library?', end_delay=2.0)

        interface_handler.typewrite('You notice the library is dimly lit, but not lit enough to easily be navigated through.')
        current_inventory = player.get_inventory()
        flashlight = None
        for item in current_inventory:
            if item.get_name() == 'Flashlight':
                flashlight = item
        
        # A penalty on player mood if they do not own a flashlight.
        if flashlight:
            flashlight.use()
        else:
            interface_handler.typewrite('The darkness scares you.')
            player.update_stat('mood', -15)
        
        interface_handler.typewrite('\nYou try to find someone in the library.', end_delay=1.5)
        interface_handler.typewrite('The library is dust-filled and seems unusually vast.')
        interface_handler.typewrite('A candlelight flickers, and random shadows seem to be moving between shelves.')
        interface_handler.typewrite("Hopefully there aren't more monsters lurking around in here.", end_delay=3.0)
        interface_handler.typewrite('As you keep walking across to the door leading to the pavilion, you feel like the books are whispering to you.')

        # The player loses their flashlight if they own it, otherwise the player will lose some of their coins, providing they have coins in the first place.
        if flashlight:
            interface_handler.typewrite('\nYou accidentally drop your flashlight and it turns off, making a loud echo.', end_delay=2.0)
            interface_handler.typewrite('It is dark again.')
            interface_handler.typewrite('You reach for the flashlight.')
            flashlight.use()
            interface_handler.typewrite("You'll just have to navigate in the dark.", end_delay=2.5)
        else:
            _, player_coins = player.get_stat('coins')
            if player_coins:
                interface_handler.typewrite('Unable to see clearly, you accidentally drop some of your coins.')
                player.update_stat('coins', -int(0.25 * player_coins))
        
        interface_handler.typewrite("\nYou finally reach the far end of the library, only to find that the door to the pavilion is... already open.")
        interface_handler.typewrite("A faint breeze brushes past you, carrying the scent of ink and old paper.")
        player.speak("...Was someone just here?")
        interface_handler.typewrite("You step through the door slowly, one foot at a time.")
        interface_handler.typewrite("The whispers behind you stop.")
        interface_handler.typewrite("Silence.")

        audio_handler.stop_music(2500)
    
    @staticmethod
    def chapter_seven():
        """
        Starts the seventh (last) chapter of the game.
        """
        audio_handler.set_volume(1.0)
        audio_handler.play_music('./assets/music/dawn_of_the_doors.mp3', 5000)
        game_handler.increment_chapter('The Bell... Rang...?')

        # A simple ending to the story.
        interface_handler.typewrite('You step into the pavilion.', end_delay=2.0)
        interface_handler.typewrite("But the outside world isn't what you remember.", end_delay=1.5)
        interface_handler.typewrite("The light is... too bright. The sky, too blue. It's not even raining anymore.")
        interface_handler.typewrite("Birds chirp... and a cockatoo screams.")

        player.speak('Where... am I?')
        interface_handler.typewrite('\nYou look around.', end_delay=2.5)
        interface_handler.typewrite("A teacher walks by and greets you like nothing happened.")
        interface_handler.typewrite("She doesn't mention the monster. Or the library... which, when you turn around, is brightly lit again?")
        player.speak('Did I dream it all?')
        time.sleep(4)
        audio_handler.play_sound_effect('./assets/sound_effects/bell.wav') # Here, the miracle of the bell actually ringing occurs.
        interface_handler.typewrite('Oh look. The bell rang.', end_delay=1.5)
        interface_handler.typewrite('It did actually ring.')
        interface_handler.typewrite('Lunch ended. Time to go to math class now, huh.', end_delay=2.5)

        interface_handler.typewrite('\nTHE END.')
        audio_handler.stop_music(10000) # A gradual end to the game's music.

# OBJECTS: these objects allow the use of the properties and behaviours relating to the specific class.
audio_handler = AudioMaster()
interface_handler = InterfaceMaster()
game = Game()
game_handler = GameMaster()

player = Player('You')

# The following line defines a block of code that will only run when the main.py script is run directly, and not when it's imported as a module into another script.
if __name__ == '__main__':
    game.intro()
    game.chapter_one()
    game.chapter_two()
    game.chapter_three()
    game.chapter_four()
    game.chapter_five()
    game.chapter_six()
    game.chapter_seven()
