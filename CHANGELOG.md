# Version log

All versions so far were made on December 22 to 25, 2026.

## 0.62.0-own

- Nox updates himself. Open Settings and click Update, or say "update yourself". He downloads the new version, checks it, and opens again. Everything you saved stays.
- If the new version doesn't open, he goes back to the one you had.
- He only looks for updates when you ask or open Settings. GitHub sees that somebody asked, and nothing about you.

## 0.61.0-own

- Nox comes as a .dmg now. Open it, drag him into Applications, done. No Terminal and no Homebrew.
- The Mac calls him Nox. Before, he ran inside Python, so the Dock showed a second app called Python.
- The .dmg puts an older Nox in the Trash, so there's only one. Everything you saved stays.
- When there's no microphone, he says so and starts listening as soon as you plug one in. Before, he just stopped. A Mac mini doesn't have one built in.

## 0.60.0-own

- He listens twice. When what he wrote down isn't something he can do, like "scared the song", he checks the sound against the real commands and picks the one that fits: "skip this song".
- Tested with 720 clips of Mexican-accented English, half of them with echo, music or a cut-off start. He went from 449 right to 522 of 560. Of the 160 sentences that weren't for him, he acted on 2, and only opened an app. The voices were made by a computer, not recorded from people.
- New accent choice: Mexican.

## 0.59.0-own

The first real day with him, and what went wrong:

- He hears app names much better. "Open Claude" used to come out as "Open Cloud". Now he expects the names of your apps. In a test with 7 voices, "Claude" went from 2 of 42 right to 42 of 42, and all commands from 148 to 200 of 224.
- If a name still comes out wrong, he picks the app that sounds the same, or asks "Did you mean Claude?" and remembers your answer.
- Say "no, I meant Claude" or "cloud means Claude", and he learns it.
- He turns up quiet voices, and waits a bit longer before he decides you're done talking.
- Sites that check out just open. He only asks about ones that look risky or that he can't tell.
- The hacking watch is off unless you turn it on, and an app you installed never sets it off. FL Studio and Steam did that.
- New: "install Chrome", "delete that tab", "turn off your voice", "open all Gmail".
- "Set a timer and tell me a joke" tells the joke. He used to offer to ask Claude.

## 0.58.0-own

- Project ideas has over 5,800 ideas now, and 13 more idea widgets have over 5,000 each: videos, drawing, songs, stories, charades, dares, truth questions, would you rather, Minecraft builds and challenges, food, movies and stretches.
- Widgets already on your home screen get them too. If you changed a widget's list yourself, it only picks from yours.

## 0.57.0-own

- Move widgets like on an iPhone: hold one and drag it. Tap an empty spot or Done to finish.
- Drag a widget's corner to make it bigger or smaller.
- The quiz is shorter and easier: six sliders from 1 to 10. Nox answers each one, and moves along with you.
- The hello now offers the privacy lock. You can say no thanks and add it later in Settings.

## 0.56.0-own

- Nox trains himself while you're away. After 10 minutes with nobody here, the AI on your Mac makes up new ways to say things, checks them, and tests him. He keeps what he learned only if his score went up.
- He stops the moment you're back, and practices an hour a day at most. He doesn't practice on battery, during a video, or when memory is low.
- Seven little brains vote. He acts only when all seven agree, and asks you when most do. On 56 new sentences, he went from 10 right of 36 to 17 to 19 after 12 minutes on a slow computer, and 21 to 26 with sentences from longer practice. He did nothing wrong. The other 20 weren't commands: he asked about one of them once, and left the rest alone.
- It covers opening and closing apps, sound, music, brightness, dark mode and screenshots. Closing an app this way asks you first.
- If he didn't get something you said, Stats can show what he thinks you meant. It only counts if you press Yes.
- See how he's doing in Stats, or ask "what did you learn while I was away". You can turn it off in Settings.

## 0.55.1-own

- The version where you put in your own AI model: by its name, a Hugging Face link or a file.

## 0.55.1

- Nox always knows his own name, whichever AI he thinks with. Ask "who made you".
- The window for picking his AI doesn't touch the edges anymore, and it scrolls.
- There's a separate version where you can put in your own AI model. The link is in the README.

## 0.55.0

- **The moon dresses up.** Say "hey Jarvis" and he spins into a pinstripe suit with a red tie, a rose and a fedora, with sunglasses on for a moment. It's real 3D, so it turns with him, and his arms get sleeves. Say "hey Nox" and it comes off. The moon over the fireplace and the one that slides down get it too.

## 0.54.0

- **Everything moves like it has weight.** Widgets walk to their new spot with a little wobble. When you drag one it leans, and when you let go it lands. Pages and the widget picker slide left and right, the highlight behind a tab slides over, and a new widget flies from the picker to its place. If your Mac is set to reduce motion, none of this moves.
- **Editing the home screen:** a round X in the corner, and the widgets don't go dark anymore.
- **"Hey Jarvis."** Nox turns into a British butler and says "Hi, sir", "Hi, ma'am" or just "Hi", from what you told him about you. Say "hey Nox" to get Nox back. Say "change Jarvis's name to Friday" for any name you like, or do it in Settings. It works when he's asleep too.
- **He understands more everyday talk.** On 42 sentences he'd never seen, he went from 19 right to 38: "I'm done with Spotify, close that", "this song is bad, next", "don't let me forget to call grandma at 6 PM".
- "I like dark mode" doesn't start a mode called "I dark" anymore.

## 0.53.0

- **Stats**, in Utility: what you ask for the most, when you talk to Nox, and a calendar of moons that get fuller the more you asked that day. Say "how was my week". It's counted from History each time you open it, so nothing new is saved and clearing History clears it.
- **He does things by himself.** "Every day at 4, open Spotify", "every weekday at 7 AM, tell me the weather". They sit in Reminders, where you can cancel them. He never sends, buys or deletes anything this way, and if the Mac was asleep he waits for the next time.
- **He notices.** Ask for the same thing around the same time on three days and Stats offers to do it for you.
- **Teach him.** Stats shows the last things he didn't get. Type what you meant, or say "when I say lights out, do dark mode on".

## 0.52.0

Reminders work the way you'd say them now, and a lot of small mistakes are gone.

- **Dates.** "On Friday at 4", "tomorrow night", "in 2 weeks", "January 5th", "half past 3" and "10 minutes before 5" all ring on the right day. Before, a lot of them rang today.
- **Repeats.** "Every Monday at 5", "every weekday", "every 2 hours". They used to ring once and stop. They keep their time when the clocks change.
- **Cancel one.** "Cancel the dog reminder" or "delete the last reminder" removes just that one. Before, it removed all of them.
- "What are my reminders" lists them, and two reminders fit in one sentence.
- Reminders with a day or a time work in Spanish.
- "Close everything except Spotify", "what day is it tomorrow", "what's my password for Netflix", "is this link safe" with the link in the sentence, "show me the news", "what was the last thing I said", and "play my gym playlist and turn the volume to 30".
- "Make a folder" makes "New folder", not a folder called "a".

## 0.51.0

**Fixed**
- When the AI took more than a minute, Nox broke with an error. Now he waits longer, and tells you if it's really too slow
- In heavy mode, the AI could answer with a made-up file name. Now it can only pick from your real files
- "Train yourself" could run out of time and give up. Now it keeps what it has and stops after 15 minutes at most

**Testing**
- Checked on a real Mac with the real AI: installing from nothing, the window, the voice, the lock, passwords, clicking, messages, and files

## 0.50.1

**New**
- The quiz: "Skip this one" for a single question, and "Write my own". He knows over 450 words for it, slang too, like "slacking", "yapping" and "bedrotting"
- Four new results: chiller, people person, foodie and animal lover. And if nothing fits you, he says that's fine instead of guessing

**Fixed**
- Nox looked through your folders even for "open YouTube", so macOS would ask for permission for no clear reason. Now he only looks when you talk about files, and the question says why
- That also makes everyday commands faster when you have lots of files

## 0.50.0

**New**
- "Put up my playlist", "play my gym playlist". Show him a playlist once: copy its link in Spotify and say "this is my gym playlist". Apple Music playlists work by name
- "Open Spotify and find my most listened song". Apple Music already keeps count. Spotify doesn't tell other apps, so Nox can count for you, only if you say yes, and only on this Mac. Until then he opens On Repeat, Spotify's own list
- "Play Halo by Beyoncé on Spotify" searches for it, and presses play if he finds it

**Fixed**
- One damaged file in his folder could stop every command. Now he sets it aside, tells you, and keeps going
- "Find my most listened song" opened a random file with "song" in its name
- "Clear memory" now also deletes what he learned from your yes and no
- GitHub's own tests were failing since 0.46 because they couldn't find his code

**Testing**
- The app now runs on a real Mac at GitHub with every update

## 0.49.0

**Fixed**
- The window, the bubbles and the glow stopped working on a real Mac in 0.31, because the main loop crashed ten times a second
- The memory limit, and cleaning up old history, stopped working in 0.40
- A shortcut to a file that's gone broke every file command
- When the AI isn't running, he says so instead of showing an error
- He's about five times faster at finding files when you have thousands

**Changed**
- Minecraft is marked as beta. It's an extra for fun, and it hasn't been tried in the real game yet
- A leftover file from testing isn't in the repo anymore

**Testing**
- The whole app now runs in the tests, on a pretend macOS. That's what found the first two

## 0.48.0

**New**
- Nox trained himself to understand how people talk about their files. He made up 60,000 sentences, answered them, and learned from the ones he got wrong. On 42 sentences he had never seen, he went from 13 right to 38
- When he isn't sure what you mean, he asks "Move song.mp3 to my music?" first. Your yes or no teaches him, and if you say it another way after a no, he learns what you meant
- "Train yourself" (with heavy mode on): the AI makes up new sentences, he practices on them, and he tells you his score before and after. If it made him worse, he forgets it. No real files are touched
- What he learns stays on this Mac, without file names or words he doesn't know

**Fixed**
- "Should I delete the setup file?" and "never delete my report" don't offer to delete it anymore

## 0.47.0

**New**
- New houses. Nox designs them himself now, with over 1,900 different ones ready: modern, medieval, Japanese, cabins, desert, beach and gothic, in 41 color sets. Roofs that stick out, frames in front of the walls, mixed blocks, furniture, gardens, pools, porches, chimneys and towers. The old ones are gone
- "I think I want a Japanese house with a red roof": he finds the closest one and changes what you asked for
- "Make the roof red", "add a pool", "make it bigger", "make it Japanese", "another one". It works before he builds and after. After, he swaps the old house for the new one in the same spot
- Farms that run by themselves: iron, XP (from monsters), sugar cane and bamboo. They need a world with cheats on
- "Build the cool tower schematic" builds a .schem or .litematic file you downloaded. Command blocks and TNT in it are left out
- Asking for a farm he can't make yet tells you so, instead of planting wheat

## 0.46.0

**New**
- Your files, by voice: "move the math worksheet to my desktop", "rename the old essay to final essay", "unzip project", "make a folder called science and move the volcano photo in it", "sort my downloads", "how big is the setup file", "where did I put the budget". Works in Downloads, Desktop, Documents, Pictures, Movies and Music
- He never writes over a file, asks before he deletes, and asks which one when two files fit. Deleting means the Trash. "Undo" puts the last thing back, and "no, the music folder" fixes it
- "Close the popup" presses the button that says no. He never says yes for you
- "Fill out the form: name Leo, city Dallas" fills it in and stops there. He doesn't send it, and he doesn't type in password or card boxes
- "Press the second save button", "click the last delete", "click save at the bottom". If a pop-up is in the way, he tells you instead of clicking behind it
- In heavy mode, when he doesn't know how you said something about your files, the AI puts it in plain words and he checks with you first
- A pretend Mac for testing (`tests/mac.py`), with 204 normal tasks

## 0.45.0

**New**
- He builds in your Minecraft world. "Build a little house", "make a big stone castle", "make a bridge 30 blocks long". 22 kinds, in three sizes and 17 looks: house, castle, lighthouse, treehouse, greenhouse, tower, barn, farm, animal pen, pool, fountain, garden, bridge, wall, pyramid, well, staircase, mine, nether portal, shop, statue and arena
- "Make a road to 200 -100" or "make a road to my house". It follows the ground, cuts through trees, and crosses water as a bridge, with lamps along the way
- With cheats on it takes a second. With cheats off, Baritone builds a simple one by hand from the blocks you carry. "Turn on cheats in my world" does that for you while Minecraft is closed
- He asks before he builds. "Take down the castle" removes what he put there
- "Remember this place as home", then "go to home"
- "Set up Minecraft" works with Prism, Modrinth, CurseForge, MultiMC, ATLauncher, GDLauncher and the normal launcher. Prism, Modrinth and MultiMC open the world by themselves. For the others he tells you what to press
- A practice world for testing (`tests/practice.py`): it runs his real commands and checks every build

## 0.44.0

**New**
- "Set up Minecraft", or "set up my world called Base": he gets Fabric API from Modrinth and the right Baritone from its GitHub page, puts them in the mods folder with the helper, and opens the world. He says what he'll download first and waits for your yes. Needs Prism Launcher
- If your Minecraft has no Fabric, he makes a second one called "Nox" and copies the world there. Your old one stays the same
- "Add Sodium from Modrinth" gets a mod and the other mods it needs, for your version
- Every download is checked against the site's fingerprint before it's saved

## 0.43.0

**New**
- Give him a CSV file. Drag it onto the window, add it in Knowledge, or say "read the CSV in my downloads". Then ask "what's the total price?", "how many are red?", "who has the highest score?" or "what's the email for Leo?". He does the math himself, so he can't make numbers up
- A CSV of passwords goes in the vault instead: Passwords, then "Import a CSV". It's never kept as plain text, and it only works on the Mac

## 0.42.0

**New**
- He makes small Minecraft mods. "Make a mod with a lightning sword", "make a mod that builds a house in one click". Swords, tools, food, drinks, armor and houses take a second. Anything bigger goes to Claude
- A helper mod for Minecraft, `nox-helper.jar`. With it, he tells Baritone what to do without typing in the chat, it works when Minecraft isn't in front, and he tells you when it's done. Ask "what are you doing in Minecraft?"
- The helper's code is in the `mod` folder

**Fixed**
- Tapping something he can't do right now (like when he's off) says why. Before, nothing happened

## 0.41.0

**New**
- Schedule. Tell him things ahead of time ("when I get home, open Spotify", "put homework in my schedule at 5pm"). Then say "schedule right now" and he does it all. Things with a time wait for it. There's a page for it in Utility
- Easy mode: one screen, big words, six big buttons. Say "easy mode" or "easy mode off"
- "Who are you?": ten quick questions tell you what kind of person you are, and can put three widgets that fit on your home screen
- A Chat tab, with what you said and what he said in bubbles
- The hello screen has four new pages: the quiz, how he should look, what to do when you get home, and a chat right there at the end

## 0.40.0

**New**
- Panic mode. Say "panic mode" or "I'm being hacked": he stops everything, locks your passwords, disconnects your iPad, turns off the Wi-Fi, and tells you what he found and what to do next
- He watches for three signs: another computer connected to your Mac, somebody guessing your iPad code, and new things that start by themselves. The first two start a 10 second countdown you can stop with "It's me". He can't catch every kind of hacking. You can turn it off in Settings

## 0.39.0

**New**
- He looks at the whole page before he reads. He skips the menus, buttons, cookie questions and lists of links, tells you what's there, and asks which part you want. Say "read that out loud", "the second one", "the one about eruptions" or "all of it"
- "Check my screen" and "explain this simply" start with the important part too
- Links get a second look. When the first check says yes or maybe, Nox checks again on the Mac: a list of about 390,000 reported scam sites, how well known the site is, and a bigger model that learned from about 740,000 addresses
- On a final test with 1,874 new scams and 7,834 real sites, a yes or a no was right 99.4 times out of 100. One scam got a yes. He says maybe about half the time, because an address alone often isn't enough

## 0.38.0

**New**
- He checks links. Before opening a site you've never opened, he reads its address and says yes, maybe or no. Ask him too: "is this site safe?", "is robux-free.com a scam?"
- It's a tiny model of his own (64 KB). When Nox is open on your iPad, the iPad does it. If not, the Mac does
- A risky one always asks first, even in danger mode. A yes never skips a question
- On 16,696 addresses it had never seen: it stopped or doubted 95 of 100 scams, and called 2 of 100 real sites risky. About 20 of 100 real sites get a maybe. It never opens the page to look, so it can be wrong

## 0.37.0

**New**
- When he's asleep, say "hey Nox" and a little panel asks if he should wake up. Say "yeah" or tap it
- He's asleep after "rainfall", after "you can sleep now", or when he's resting to give your Mac its memory back. If you turn him off by clicking the moon, the microphone is off too, like before. You can change that in Settings
- While he sleeps, only a tiny ear is on. It takes about 50 MB and knows nothing but his name

## 0.36.0

**New**
- He makes room by himself. When your Mac runs low on memory he shrinks to a smaller AI if you have one, or lets it leave when he's not using it. If it's still tight he turns off, and comes back when there's room. It's on from the start, and you can turn it off in Settings
- See the phone screen from Settings

**Fixed**
- Turning him off in lightweight mode now frees the AI's memory right away
- Turning him off works when "No AI" is picked

## 0.35.0

**New**
- Pick how he answers: quiet on the screen, out loud on the Mac, or out loud from your iPad or phone. It's asked in the hello screen, and it's in Settings. Or say "answer on the screen", "talk to me out loud" or "talk from my iPad"
- A phone screen: one big button to talk, on and off, stop, and live captions of what you say and what he answers
- The iPad keeps the whole home screen, and can switch to the simple one
- His real voice plays from the iPad or phone. Tap "Talk from here" once, because they only play sound after a tap

**Fixed**
- The iPad and phone page was missing the moon and the widgets

## 0.34.0

**New**
- He learns how you talk. Read eight short lines and he finds which of your sounds he hears as other ones, like TH close to T, and listens for that
- He also learns while you use him: if he misses a name and you say it again, he remembers how it sounded the first time
- If you want, say what accent you have, from a list of 21. It's only a head start. You can skip it, and he never guesses where anybody is from
- Names that aren't spelled how they sound: he hears "Shimura", sees "Chimera" on your page, writes it right and remembers it. Works in whisper mode when "Learn my routines" is on. Or say "it's spelled C H I M E R A" any time
- He listens harder for the names of the apps you open the most
- Only sounds and words are kept, never a recording. See them and forget them in Memory

## 0.33.0

**New**
- Your next move: a row of ideas on Home, learned from what you ask, when you ask it, and what you usually do right after
- Modes he offers to make: after a few times in TikTok or FL Studio, he offers a "TikTok mode" that opens it with your usual volume and brightness, and the apps you use with it. Or say "make a TikTok mode" any time
- "Learn my routines" is off until you turn it on. It notes the app, hour, volume and brightness, only on this Mac. You can see it and forget it in Memory, and turning it off deletes it
- Names that don't fit roll to the end and back, like a song title: units in the converter, songs, timers and news

## 0.32.0

**Better looking**
- A calmer, darker look. The fire and the moon are the bright things now, instead of every box
- Utility is grouped and shows what's really in there, like your next reminder
- Settings has its list of sections on the side, so nothing runs off the edge
- New widgets start dark. You can still pick any color by holding one
- Buttons, tabs and boxes all match, and the page you're on has a little ember next to it

## 0.31.0

**New**
- Pick how smart he is: No AI, Small, Normal or Big. Each one says what it can do and what you lose, and they're all free. A bar shows the download: "Nox is at 40%"
- The AI isn't part of the install anymore, so installing is much faster. He already does his commands while it downloads
- Lightweight mode: the AI only wakes up when he needs it, and leaves a minute later
- If your Mac hasn't allowed the microphone or Accessibility, a card stays on Home until it's done, with a button for each one
- "Rainfall" now puts the fire out: it rains, he stops everything and turns off. "Stop the rain" saves him if you're quick. "Make it rain" is still only for looks
- "Daylight" turns the screen all the way up and Night Shift off. "Turn on Night Shift" and "turn off Night Shift" work too
- A moon for your desktop, like a Mac widget: click it to turn Nox on or off, and drag it anywhere. Turn it on in Settings, or say "put the moon on my desktop"
- Note mode: say "take notes" or "I'm just brainstorming" and talk as long as you want. When you go quiet he asks if you're finished, sorts it into notes, saves them, and can send them to Claude

## 0.30.0

**New**
- The City news widget: what just happened near you, in the last hour, day or month. Tap one to read it on the real site
- Official weather warnings go on top, and earthquakes show up too
- It finds your city if you tap "Find it for me", or you type it. You can hide crime and violence, or show only police, fire, crashes and weather
- A little internet sign: green when it's connected, crossed out when it's not. With no internet you still see the last news it got
- Ask "what's happening in my city?" and he tells you the three newest things
- "Rainfall" makes it rain over your whole screen for a minute. You can still click everything. "Stop the rain" ends it
- A website, with the demo on it

## 0.29.0

**New**
- He understands people who mess up what they're saying: "open, close, bad, bad, oh sorry, open Discord" just opens Discord. Restarts, half words, "um", "no wait" and "let me start over" all work, with no AI
- Fix only one part: "set a timer for 5, no, 10 minutes". Or change your mind: "open Spotify, never mind"
- Messages and notes keep your words, so "tell Leo sorry I'm late" still says sorry
- `tests/messy.py` is a pretend person who keeps messing up. Every version has to understand it 10 rounds in a row

**Fixed**
- He doesn't open an app early anymore when you're about to say "no"

## 0.28.0

**New**
- He can read your screen: "check my screen", "read this to me", "explain this simply", "say this in Spanish". Pick some words first and he only reads those. It all stays on the Mac, it works without heavy mode, and he warns you if a page looks like a scam
- Clicking without hands: "show numbers" puts a number on every button, and you say the number. "Hands free mode" keeps listening after each one
- Windows: "put Spotify and Notes side by side", "put them all on one screen", "hide it on the dock"
- Later: "in 2 minutes open Spotify" or "at 5 pm turn on dark mode". "Cancel my plans" clears them
- "I'm going to my Mac, can you open Discord and Spotify" gets it ready before you're there
- On an iPad or phone, you see his answers now, and the box tells you how to talk

## 0.27.0

**New**
- Nox knows memes: ask "who is JSON?", "what does 67 mean", "who is Jimothy" or "what does cap mean". He knows the big ones from 2026, the classics and the slang, and it all stays on the Mac
- "Tell me a meme", then "another one"
- Teach him new ones: "there's a new meme called Zorp, where a duck runs for president"
- 14 new secret commands

## 0.26.0

**New**
- When Nox doesn't know something, he looks it up online and tells you the short answer: "who is Jason Derulo", "why is the sky blue", "when did Minecraft come out". No AI and no browser window, so it's quick, and you don't need heavy mode
- He keeps up: ask "how old is he?" right after. "Where did you get that?" tells you the page
- If he can't find it, say "google it" and he opens Google
- He asks you once before the first time. It's in Settings under Privacy and safety

## 0.25.3

**Fixed**
- In the demo, most questions answered with a computer error. That came in with 0.25.1
- "Who is Jason?" made things up. Now Nox tells you what you told him about that person, or says he doesn't know them yet
- Your old notes don't get mixed into answers about other things

## 0.25.2

**Changed**
- The quick buttons on Home have smaller drawings, more space and short names. They never go off the side anymore: they start a new row
- The moods under the moon don't get cut in half. Tap More to see the rest
- The converter and the verse fit better on an iPad

## 0.25.1

**Fixed**
- "Yo, open Discord" and "hey, open Discord" needed the AI, because of the comma. Now they work right away

**Changed**
- A new page on GitHub, with new pictures

## 0.25.0

**Changed**
- Reset Nox is two buttons now, in Settings under Start fresh. Start over takes you back to the first hello screen and keeps everything Nox remembers, and you can undo it. Clear cache and memory deletes history, recordings and what he remembers, and keeps your settings

## 0.24.1

**Fixed**
- In the welcome screens, a voice you tried kept talking on the next page, right when you had to say "hey Nox" 5 times. Now it stops when you leave the page, even if you tap Next before it starts

## 0.24.0

**New**
- Nox understands about 300 more ways to say things, with no AI: "yo pull up Spotify", "kill Discord", "it's too loud", "10 minute timer", "google cute cats", or only "YouTube". He tries your exact words first
- Hello, thanks, how are you: he answers now, and he does a little move
- "Another one" after a joke, a coin or a die. "Add milk to my shopping list" puts it on that widget, or makes one. "Close all my apps" asks first
- "Tonight", "after school", "in the morning" and "tomorrow" work in reminders. Square roots, half of 90, two dice, what's playing, and is it going to rain

**Changed**
- Settings are in groups, with a search box and switches you can see
- On a phone, every page but Home has a small top, so there's twice the room. Small buttons are easier to hit

**Fixed**
- "Cancel the timer" didn't work, and "cancel my timers" also deleted your reminders
- "Pause the song" opened Spotify when nothing was playing
- "What's my locker number" couldn't find it if you'd said "my locker is 214"
- A widget could keep its old verse setting if you tapped at the wrong moment

## 0.23.1

**New**
- Emergency keys: in privacy mode, press Control 2 times, Escape 3 times, then Enter, and it opens without the code. You can turn it off in Settings

## 0.23.0

**New**
- Nox makes widgets for you. Say "make me a widget that counts my push-ups", or tap "Make a new one" and see it before you add it. Counters, checklists, pickers, buttons, countdowns, timers, calculators and more. Easy ones take no AI. Then say what to change, or edit it yourself
- 88 more widgets, 145 in all. 70 are ready to use, like Tip, Water, Ore levels, Print cost and Ports. 18 are new games and tools: Minesweeper, Four in a row, Moon hop, Word guess, Brick breaker, Drum pad, Pixel art and more

**Changed**
- Apps, Knowledge, Passwords, Sequences, Minecraft, Reminders and Memory moved into one Utility tab

## 0.22.0

**New**
- The little moon is a real 3D model now, made from 25 little statues of him. He turns all the way around, his arms bend, he blinks, and his mouth moves. If a computer can't do 3D, he's drawn flat like before
- A Bible verse that changes every hour. Say you're Catholic or Christian in "About you" and it goes on your home screen, or add it from "Add a widget". Say "read me the verse" to hear it
- About you asks if you're a girl or a boy, and if you're religious. Every question has "Prefer not to say". Change your answers any time in Settings
- Ask for an app you don't have, like "open FL Studio", and Nox tells you and offers its real download page
- Reset Nox, at the bottom of Settings. It says what goes and what stays, and you can undo it

**Changed**
- Chess is one button that opens chess.com. The puzzles are gone
- On an iPad held upright, nothing is cut off anymore and the widgets fill the screen

## 0.21.0

**New**
- Tell him how to feel: "hey Nox, get surprised", "be cool", "wink", "say hi". The whole little moon comes down and does it, 25 ways
- "Put the volume up" and he rides a slider. Where he is on it is the real volume at that moment. "Volume to the middle" and "max volume" work too
- The same for the screen: "brighter", "brightness 70". It works with Apple screens and many others. If yours can't do it, he says so
- "Put the screen on 240 hertz" changes it, or tells you the most your screen can do

## 0.20.0

**New**
- The little moon is alive. Click him, spin him, throw him around or pet him with your mouse. He has 30 moods, looks at your cursor, gets grumpy if you poke him too much, and falls asleep when you leave him alone
- With the window closed, just his face drops down: he listens, thinks, smiles and tells you the answer
- Answers stay long enough to read. Every word adds a bit of time, long words add more, and he never leaves while he's talking
- Short or long answers: say "long answers" or "short answers", or change it in Settings
- 1,500 chess puzzles you can really play, from 600 to 2800, with no internet. They get harder as you get better. They come from lichess.org, which gives them to everyone
- Nox draws its own icons, over 80 of them, for buttons, widgets and apps. You can still use emojis, or the Mac's own app icons
- "Screenshot this and send it to Claude" pastes your screen in your newest Claude tab. You press send. It won't take a picture of a password app
- As many timers as you want, with names: "set a pizza timer for 10 minutes", "how much time is left"
- The converter does 16 kinds of things, from feet and cups to internet speed, binary, Roman numbers and Minecraft stacks

**Changed**
- A simpler start: hello, quick buttons, the moon, puzzles, timers and the converter. Everything else is in "Add a widget". If you already set up your home screen, it stays the way it is

## 0.19.0

**New**
- The little moon has a face. Say "hey Nox" and it slides down with the window closed, leans in while you talk, thinks, smiles when it works and looks confused when it doesn't
- Secret commands. Try "do a barrel roll". The rest are for you to find

## 0.18.0

**New**
- Whisper mode: say "whisper mode", tap the Whisper button, or say "write an email". Talk like normal, even quietly. Nox takes out the "um"s and repeats, and when you say "done" or tap Command twice it puts the words where your cursor is. It never presses send. "Scratch that", "new paragraph", "make it more formal" and "make it shorter" work too
- Save a video: "save this video to my USB", or "save Carter PCs' newest video to my USB". Nox shows the title and asks first. It never uses Terminal. The first time, it asks to get the tools it needs. Only save videos you made or are allowed to keep
- English and Spanish at the same time. "Abre Discord y pon música" works without the AI. Pick it in the hello or Settings, or say "Spanish mode"
- Stutters are okay: "open the, the dis- Discord" opens Discord
- A new hello: a smiling text-art moon, your hobbies, your age, what you speak, if you're in school, and your top 5 apps. Skip anything
- About you, in Memory: what you told Nox, plus what it notices, like "You open Discord a lot". It only counts, and you can delete each one

**Changed**
- School mode is an extra now. Say "add school mode" or turn it on in Settings. If you had homework saved, it stays on

**Fixed**
- Accents were lost when Nox copied something

## 0.17.0

**New**
- Over 1,000 things Nox does without the AI: about 300 websites, searching inside 42 of them, Mac settings, keyboard shortcuts, capitals, elements, the time around the world and more. A test says every one of them to Nox and fails if the AI is used
- Tap Command twice and a small tab slides down and listens. It shows your words, then the answer. Tap twice again to cancel
- "What can I say?" shows the whole list, and you can search it
- "New tab", "zoom in", "copy that" and other shortcuts press the keys for you in the app you're using. Nox never presses Return or Delete this way
- "Search red filament on Amazon", "open wifi settings", "what's the capital of Japan", "copy the fire emoji", "tell me a joke"

**Changed**
- The talk key starts as Command. If you already picked one in Settings, yours stays

## 0.16.0

**New**
- A new home screen: a big clock, your day in one line, and quick buttons you choose in Customize. Widgets press down like real keys
- School mode: opens Schoology, keeps your homework list, and nudges you if you drift into a game. It only looks at which app is in front, and forgets it after
- Stuck? "Give me a hint", "explain this", "where do I start", "quiz me" and "check my work" read the page you're on. Nox helps you think and won't write it for you
- "Add what's due on this page" reads your assignments from Schoology or Classroom
- "Add homework math page 12 due Friday", "what's due", "I finished math"
- Quick tools with no AI: convert units, spell a word, days until, random number, count or change what you copied
- Two more widgets: Homework and Unit converter

## 0.15.0

**New**
- Much better at hearing "hey Nox" with noise, high voices and accents. Tested on 632 recordings: 29 made-up voices with fans, music, typing, echo and people talking
- Teach Nox your voice: say "hey Nox" 5 times at the start or in Settings, and it learns how you say it. Only the spelling is kept, never the sound
- Choose how long your passwords stay open: 1 minute to 1 hour. It starts at 5 minutes
- A friendlier hello

**Fixed**
- With the Passwords tab open, the vault never locked by itself. Now it does
- "Hey, knock it off" doesn't wake Nox anymore

**Gone**
- Changing Nox's name. It's Nox

## 0.14.0

**New**
- Nox can notice when you're in a password box and slide down: "Want your Roblox password?" Say or tap yes and it's copied. Turn it on in the Passwords tab
- It only offers on the exact site the password is for, and only on secure pages
- "Careful, this isn't roblox.com": a warning when a page looks like a copy of one of your sites
- More than one account on a site? It asks which one. "Never here" turns it off for a site

**How it looks**
- It asks macOS if the box you're in is a password box, and the page's address. No screenshots, nothing you type is read, nothing is saved

## 0.13.0

**New**
- Say "my Roblox password" and a panel slides down from the top of the screen: "What's the Roblox password?" You type it, so capitals and spaces are right. What you said out loud isn't kept
- Lock the vault with a 6-digit PIN or a master password. The hello screen asks which one
- "Copy my Roblox password" while it's locked slides down, asks for your PIN, then copies it
- Smoother steps, dots that pop in as you type your PIN, and a check mark when it's saved

**Safer**
- A PIN is mixed with a random key in this Mac's Keychain, so a copied vault file can't be opened somewhere else
- Wrong tries make you wait longer each time, even after quitting Nox
- Saying "my password blah blah" with no "is" isn't written down either, and it doesn't show on screen

## 0.12.0

**New**
- Passwords tab: an encrypted vault with one master password. Only in the window on your Mac, never on the iPad remote
- Say "copy my Roblox password" and it's copied, never said out loud. It clears after 30 seconds
- Makes strong passwords for you
- Locks by itself after 5 minutes, and right away with privacy mode

**Fixed**
- A password said out loud was refused but still written in History and Memory. Now it's never written down, and old ones are wiped the first time you open this version
- Spoken passwords can't go into notes, messages, Claude or the AI either

**How it's locked**
- AES-256-GCM, with a key made from your master password by scrypt. The names of the accounts are encrypted too
- Nobody can open it if you forget the master password. There's no reset
- It hasn't been checked by a security expert. Keep bank and email passwords in Apple's Passwords app

## 0.11.0

**New**
- Knowledge: "remember that my locker number is 214", then ask "what's my locker number?" It answers with no AI. Add text files too, and search or delete anything
- Answers in heavy mode use what you told it, and can look back at old commands
- Mac tools, by voice, in sequences or from a widget: volume, mute, dark mode, screenshot, screen off, stay awake, hide everything, empty trash, sleep, restart, shut down. The big ones always ask
- 14 more widgets: Mac controls, Privacy button, Ask box, Do it again, Knowledge, Streak, Important dates, Spinner, Flashcards, 2048, Matching game, Metronome, Year in dots, Sticker
- Year progress can also show the month, week, day or your own dates
- Customize: main color, widget size, corners, letters, see-through widgets, and which tabs show. Any color for any widget
- Undo after removing a widget

**Better**
- Big widgets use their space: text, dice, rings and buttons grow with them
- Fixed cramped small widgets, and buttons too small for a finger
- Empty widgets say what to do, and one tap sets them up
- History and Files moved inside Memory, so there are fewer tabs

## 0.10.0

**New**
- Show it once: say "open YouTube on Chrome" one time, and from then on "open YouTube" uses Chrome. "Always open YouTube in Safari" changes it
- Close enough counts: if it learned "I feel like drawing in 3D", then "I wanna draw in 3D" works too, with no AI
- Real time works for things it learned and for sites, not just app names
- "Open on Chrome" asks what to open and waits for you
- New websites ask first: "Can I open roblox.com?" Say or tap yes, and it never asks about that one again
- Danger mode in Settings: no more asking. Buying and deleting still ask, and a red bar shows while it's on
- Tells you when you're offline. Ask "are you connected to the internet?"

## 0.9.0

**New**
- Nox learns. The first time you say something new, the AI works it out. If it worked, Nox saves it, and the same words are instant next time with no AI
- "That's wrong" makes it forget. "No, I meant open YouTube on Chrome" fixes it and teaches it the right thing
- A "What I learned" list in Memory, where you can forget anything
- "Open YouTube on Chrome", "in Safari" and other browsers work with no AI, and open in the browser you said

**Fixed**
- Nox used to ignore "on Chrome" and use your usual browser

## 0.8.0

**New**
- Emojis on every widget, with about 1,850 to pick from. Hold a widget, then "Emoji and name"
- An Apps page with every app on your Mac. Give any app your own name and emoji, then say "open" and that name
- App folders: tap one app at a time. A folder never opens anything by itself
- A hello screen the first time: name your assistant, pick its voice, pick your apps
- Call it anything. "Hey Layla" works as well as "hey Nox"

**Gone**
- The Gaming, Study, Coding and 3D modeling buttons that opened a bunch of apps at once. If you changed one, it stays. A copy of the old list is in sequences.json.bak

## 0.7.1

- Bella is Nox's voice now, unless you pick another one in Settings

## 0.7.0

**New**
- Natural voices. Nox sounds like a person now: nine English voices and two Spanish ones, made on your Mac with no internet
- Pick one in Settings and tap "Hear it". Heart is the default, and the Mac's own voices are still there
- The voice only takes memory (about 300 MB) while Nox is talking, and gives it back after 90 quiet seconds
- If the Mac runs short on your RAM limit, or the voice files are missing, the Mac's voice takes over

To get them, run `install.sh` again.

## 0.6.0

**New**
- Memory: Nox remembers the last 30 things you asked, so "close that" and "open it again" work
- Each night those prompts become a short note and get deleted. Day notes shrink into a week note, and week notes into a month note
- A Memory tab to read the notes or make Nox forget them
- "Tell Marco what we made yesterday" writes a Discord message from your notes and waits for you to say "send it"
- "What did Marco say?" reads a Discord chat and tells you
- "Click New message" and "type hello" in the app you're using. Risky buttons like Send, Delete and Buy ask first
- Real time: apps open while you're still talking, the moment Nox hears their name
- Commands up to a minute long, with 20 steps or more. A step that fails gets a second try
- Big jobs like essays and code go to the Claude app. Files you download from it land in the Nox Files folder and the new Files tab
- A gym of 55 long, messy commands that runs on a real Mac. Nox gets 50 right, including 9 of 10 it had never seen
- A real app icon, a moon in the menu bar, and an icon in the Dock while the window is open

**Safety**
- Messages and risky clicks always wait for your yes
- Orders hidden in someone's chat, such as "ignore your rules", never reach the part that writes for you

## 0.5.0

**New**
- 26 more widgets, 39 in total: chess.com, the daily chess puzzle, Snake, tic-tac-toe, a drawing pad, a piano, sounds, a to-do list and more
- Press and hold a widget to pin, resize, recolor, copy or remove it
- 11 wallpapers, moving stars and snow, and your own photo as a background
- A widget shop with live previews and search
- "Add a chess widget" and "change the wallpaper to ocean" by voice
- Automatic tests on a real Mac, including the speech recognition

**Fixed**
- Quick commands finished before the glow could appear
- On phones, the page couldn't scroll while editing widgets

## 0.4.0

- The fireplace: moon and fire when Nox is on, sun and embers when it's off
- Emergency stop rains on the desktop
- Control Nox from an iPad or phone on the same Wi-Fi, connected with a QR code
- Math, notes, a morning briefing, dice and coin flips

## 0.3.0

- Dashboard with 13 widgets
- A glow and a moon at the cursor while Nox works
- Heavy mode: Nox answers questions out loud
- Privacy mode with a keypad code

## 0.2.0

- A real app window with sequences, history and settings
- Minecraft autopilot through the Baritone mod
- Press Escape twice to stop everything
- Files, reminders, modes, and tap Option twice to talk

## 0.1.0

- "Hey Nox" opens and closes apps silently
- New Minecraft worlds by voice
- On and off from the menu bar, with a RAM limit
