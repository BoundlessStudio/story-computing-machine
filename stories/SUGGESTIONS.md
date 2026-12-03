# Suggestions for the library

662 prompts from `dataset/` that most resemble the 340 original prompts in `stories/`, best match first, followed by 60 reserves to swap in for any you drop. `suggestions.tsv` has the same list with each prompt's id, score, split and the library prompt it sits closest to.

Each ranked entry gives the original dataset ID and links to the story and prompt in their title-based folder. The TSV’s `story_directory` column gives that folder name for each selected prompt. [Dataset source](../dataset/README.md)

## How the list was made

- **Score.** Three readings of each prompt (two sentence-embedding models and a word-and-phrase count) were each trained to tell library prompts from dataset prompts. A prompt's score is the average of the three, always from models that never saw that prompt.
- **Check on the score.** Library prompts were held out and scored the same way: 76% of them land above the cut that admits 662 dataset prompts, against 13% by chance.
- **Balance.** The list follows the library's mix of subjects. No subject takes more than twice its share of the library, and each gets at least half its share where the dataset has good matches. This moved 10 of the 662 places.
- **Left out.** 32 high-scoring prompts that depend on a named franchise, brand, real person or internet meme (the library has none), and 2 repeats of prompts already in the list.
- **Not used.** Votes, prompt scores and story text. The `split` column shows which prompts are in the sealed historical split.
- Each selected prompt has different wording from every prompt in the original 340.

## The 662

1. You are a Familiar, empowering and advising Magical Girls in their fights against the darkness. You did not expect to be assigned to a six-foot-six biker with bulging biceps and a beard that would make a dwarf proud.  
   `s0-019017` · [Little Fast](little-fast/story.md) · [Prompt](little-fast/prompt.md) · closest in the library: `the-final-familiar`
2. The villainess stares at the magical girls in their untransformed states in their school uniforms. "Why would you let them use you like this? Of all the candidates they could have used, they enlisted children?" she screeches.  
   `s0-019464` · [The Relief Catch](the-relief-catch/story.md) · [Prompt](the-relief-catch/prompt.md) · closest in the library: `a-safe-place-to-burn`
3. The Evil Sorceress takes her final form: a giant hawk-like bird with beautiful flaming wings. The battle is long and arduous, but you prevail. Her body disintegrates into a pile of ash as you land the killing blow. Then something in the ash stirs. A young girl rises, lost and confused.  
   `s0-043848` · [The Market Bell](the-market-bell/story.md) · [Prompt](the-market-bell/prompt.md) · closest in the library: `the-unoffered-hand`
4. After years spent locked in a tower, a princess returns home with her dress singed by fire, a broken sword, and a dragon's head dragged by a mule. No one believes her story of how she broke herself out after the prophesied Chosen Knight meant to save her failed spectacularly.  
   `s0-033144` · [The Meat Mule](the-meat-mule/story.md) · [Prompt](the-meat-mule/prompt.md) · closest in the library: `an-unreasonable-detour`
5. Genetic editing, super soldier serums, cybernetic and biomechanical upgrades, mental conditioning... all wasted on a teenage girl afraid of her own shadow.  
   `s0-028742` · [Regular Knees](regular-knees/story.md) · [Prompt](regular-knees/prompt.md) · closest in the library: `the-unfixed-face`
6. The Magical Girls were defeated, but before their capture, they released their instrument-weapons. Formerly, they always landed in the hands of either J-pop, or K-pop girl bands but this time -for some reason- the weapons choose a Finnish Death-Metal boyband. They were PAINFULLY efficient.  
   `s0-019468` · [Room at the Front](room-at-the-front/story.md) · [Prompt](room-at-the-front/prompt.md) · closest in the library: `exchange-program`
7. "Why does the King need a Paladin to tutor his daughter?" "Well, he has many enemies..." "You're not telling the whole truth are you?" "Well, she is the child by his...dalliance ... with the Dragon Queen and the Princess isn't getting along with the rest of the family...."  
   `s0-028246` · [Two Holes in the Chair](two-holes-in-the-chair/story.md) · [Prompt](two-holes-in-the-chair/prompt.md) · closest in the library: `save-that-dragon`
8. A 16-year-old schoolgirl is taken to a magical world. She slays a dragon, becomes queen, gets married, has kids, and dies 90 years later...only to wake up back at school, young and in her school uniform again, like nothing happened. She notices that her wedding ring is still on her finger.  
   `s0-017139` · [A Decent Interval](a-decent-interval/story.md) · [Prompt](a-decent-interval/prompt.md) · closest in the library: `the-unopened-ring`
9. You are an Ancient Dragon who had served the royal bloodline for centuries. Then, the famously arrogant and prideful Prince of another kingdom showed up at the capital's doorstep with an army and a demand. "Give me the princess's hand in marriage, or suffer my wrath."  
   `s0-008376` · [On a Baking Day](on-a-baking-day/story.md) · [Prompt](on-a-baking-day/prompt.md) · closest in the library: `the-gentlest-terror`
10. A furious witch decides to curse the princess of her kingdom, and transforms her into being a man. To her surprise, the newly-turned prince is overjoyed.  
   `s0-028886` · [The Second Chair](the-second-chair/story.md) · [Prompt](the-second-chair/prompt.md) · closest in the library: `an-unreasonable-detour`
11. The date has gone amazing so far. The pretty redhead with the silver pentacle around her neck is everything you've ever wanted in a woman. You're on your way back from the bathroom when a hulking demon stops you. "Just so we're clear," he asks, "What are your intentions with my daughter?"  
   `s0-047697` · [A Hair Sharp](a-hair-sharp/story.md) · [Prompt](a-hair-sharp/prompt.md) · closest in the library: `clerics-infernal-ex`
12. You are a newly Isekai’d teen, tasked with defeating some evil in a fantasy realm. However, the world you arrived in is a new one, with no ancient artifacts or powerful magics to speak of yet. You’re many centuries before this world is supposed to even begin hosting standard isekai tropes!  
   `s0-019311` · [A Hook for the Spoon](a-hook-for-the-spoon/story.md) · [Prompt](a-hook-for-the-spoon/prompt.md) · closest in the library: `tenth-world-lesson`
13. you have been given a quest from a distressed queen to save the kidnapped princess from a witch. there's just one problem, the "witch" is actually not a witch but instead her girlfriend.  
   `s0-023882` · [A Little Bald Patch](a-little-bald-patch/story.md) · [Prompt](a-little-bald-patch/prompt.md) · closest in the library: `the-final-familiar`
14. The newly crowned queen is being pressured from all sides to choose a suitor, but she isn't sure which noble house killed her father and stuck her on the throne. So she chooses the one person she knows couldn't have been involved: The thief who was caught stealing from the palace wine vineyard.  
   `s0-019483` · [Another Week on the Vine](another-week-on-the-vine/story.md) · [Prompt](another-week-on-the-vine/prompt.md) · closest in the library: `the-unopened-ring`
15. A small town discovers that the long abandoned mines beneath them are larger than previously recorded - and seem to be growing.  
   `s0-027281` · [A Six-Pounder on Lane Four](a-six-pounder-on-lane-four/story.md) · [Prompt](a-six-pounder-on-lane-four/prompt.md) · closest in the library: `the-first-kingdom-was-late-on-taxes`
16. You are the last worshipper of an ancient goddess. Today she asked you out for a date.  
   `s0-046240` · [Seven Minutes Early](seven-minutes-early/story.md) · [Prompt](seven-minutes-early/prompt.md) · closest in the library: `the-one-who-gets-tired`
17. "Greetings Mortal, I am Hera, Queen of the Gods!" the floating woman said. You look to your flustered genie asking "Is she…". She replies, looking embarrassed "Yes Master. She is apparently your soulmate."  
   `s0-008507` · [Six Tomorrow](six-tomorrow/story.md) · [Prompt](six-tomorrow/prompt.md) · closest in the library: `retired-magical-girl`
18. The young sorceress climbed into the cave. “A contest”, she proposed. “If I win I claim all your artifacts and runes.” The old wizard stood up and laughed. “And if I win you become my student”.  
   `s0-051535` · [Mind the Custard](mind-the-custard/story.md) · [Prompt](mind-the-custard/prompt.md) · closest in the library: `tea-for-the-first-guest`
19. The Evil Overlord has begun his final siege on the castle of the only kingdom not under his control. In a last ditch effort, the Princess performs a ritual to summon the Heroes of Old. However, the ritual doesn't work quite as intended...  
   `s0-047015` · [Odo of the Soup](odo-of-the-soup/story.md) · [Prompt](odo-of-the-soup/prompt.md) · closest in the library: `beneath-the-golden-stars`
20. A Witch attempts to kill the knight who has been hunting her for years by pretending to be a damsel in distress. As she discovers his ultimate weakness, she realizes she has fallen in love with him.  
   `s0-010216` · [The Good Carving Forks](the-good-carving-forks/story.md) · [Prompt](the-good-carving-forks/prompt.md) · closest in the library: `the-final-familiar`
21. Dragon dad is met with an awful choice. His daughter is BEGGING him for a pet princess for her hatchday. He loves her. He wants her to be happy! However, he doesn’t want to start a war with another kingdom. So, he gets a maiden and tells her to act like a princess.  
   `s0-029061` · [The Yellow Blanket](the-yellow-blanket/story.md) · [Prompt](the-yellow-blanket/prompt.md) · closest in the library: `the-gentlest-terror`
22. You have often described your girlfriend as a goddess and why wouldn't you? After all she is beautiful, wise, 9 feet tall, has eyes that literally glow with holy fire, is well into her ten thousands and most of all charming and caring  
   `s0-027658` · [Six Tries at the Handle](six-tries-at-the-handle/story.md) · [Prompt](six-tries-at-the-handle/prompt.md) · closest in the library: `she-literally-has-wings`
23. You are widely regarded as one of the best healers in the kingdom, but what no one knows is that your magic doesn't exactly get rid of the damage-It just moves it somewhere else.  
   `s0-038276` · [The Price of a Stool](the-price-of-a-stool/story.md) · [Prompt](the-price-of-a-stool/prompt.md) · closest in the library: `the-thousandth-fall`
24. A young goblin was excited to be apprenticed to the blacksmith. A respected trade, new skills, proud parents, and the eye of the pretty young kobold learning under the silversmith down the road. And then the adventurers came.  
   `s0-042947` · [Which End?](which-end/story.md) · [Prompt](which-end/prompt.md) · closest in the library: `the-five-minute-warranty`
25. You are a young prince. For years you've been guarded (and sometimes restricted for your safety) by a knight protector in heavy armor who has a hollow voice. One day at a royal banquet a beautiful woman waits for you by the stairwell. "Be cautious my prince, I am limited without my armaments."  
   `s0-027655` · [All Forty Steps](all-forty-steps/story.md) · [Prompt](all-forty-steps/prompt.md) · closest in the library: `strength-of-ten`
26. The dragon is really insistent on the young human being their magical apprentice.  
   `s0-051304` · [Two Holes in the Crown](two-holes-in-the-crown/story.md) · [Prompt](two-holes-in-the-crown/prompt.md) · closest in the library: `the-gentlest-terror`
27. A youth went around town, asking the elderly about their greatest achievements. In piecing together their brilliant, heroic tales, a dark and hidden history of the town's founding became apparent.  
   `s0-037822` · [Three Lines Apiece](three-lines-apiece/story.md) · [Prompt](three-lines-apiece/prompt.md) · closest in the library: `an-r-with-four-legs`
28. 4 years ago you got teleported to another world where humans can use magic by chanting. You are now known throughout the kingdom because of your unparalleled casting speed and the ability to cast multiple spells at the same time. In your previous life, you were a beatboxer.  
   `s0-037766` · [Wait for the Catches](wait-for-the-catches/story.md) · [Prompt](wait-for-the-catches/prompt.md) · closest in the library: `spells-from-every-block`
29. They say that after King Charming died, she wasn't the same. When she sang, crows and vultures circled, and beasts carried out her orders, thus began the terrible age of the widowed Queen White.  
   `s0-040956` · [The Blue Coat](the-blue-coat/story.md) · [Prompt](the-blue-coat/prompt.md) · closest in the library: `the-wolves-kept-watch`
30. An adventuring party travels to an old kingdom. Their immortal party member happens upon a grand and beautiful structure, he/she is overwhelmed with rage as memories of the slave labor used to build it come to.  
   `s0-019494` · [The Hare with One Ear](the-hare-with-one-ear/story.md) · [Prompt](the-hare-with-one-ear/prompt.md) · closest in the library: `the-white-marble`
31. A group of female and non-binary adventurers go around exploiting poorly worded curses/prophecies/enchantments proclaiming that "no man" shall do this or that thing.  
   `s0-018217` · [The Slice of Pear](the-slice-of-pear/story.md) · [Prompt](the-slice-of-pear/prompt.md) · closest in the library: `the-town-beneath-the-dance`
32. You are a dragon living within the mountains overlooking a small village. No human craftsmanship can match the way dragonfire shapes steel and you are renowned for your metalworking. For years your only rule was no weapons. After what you saw today, your going to make an exception.  
   `s0-026745` · [Sewn to Last](sewn-to-last/story.md) · [Prompt](sewn-to-last/prompt.md) · closest in the library: `the-last-thing-i-could-fix`
33. You are convinced you are the only person who loves your little sister. Break my heart, please.  
   `s0-047793` · [Bread Traffic](bread-traffic/story.md) · [Prompt](bread-traffic/prompt.md) · closest in the library: `the-sister-behind-her-smile`
34. Magic hasn't been practiced for generations, and the modern world is all but devoid of it. By some twist of fate, you are born with a slight aptitude for magic, and a familiar seeks you out; an ancient and proud familiar that only allies itself with the most powerful magic user in the world.  
   `s0-005220` · [With Greater Dignity](with-greater-dignity/story.md) · [Prompt](with-greater-dignity/prompt.md) · closest in the library: `the-late-familiar`
35. As a blacksmith of a small village, you double as a weaponsmith. One day, a group of adventurers enters your smithy with a broken ivory sword that they dare you to fix it. As you run your fingers over the familiar ancient engravings, you hear a voice whisper in your mind. ‘Hello, old friend’.  
   `s0-046973` · [The Letter with a Tail Like a Fishhook](the-letter-with-a-tail-like-a-fishhook/story.md) · [Prompt](the-letter-with-a-tail-like-a-fishhook/prompt.md) · closest in the library: `the-last-thing-i-could-fix`
36. In great kingdom far away, a young dragon wants to become a knight. The knights are fine with it, but the princess isn't.  
   `s0-032840` · [The Man Who Brought a Goat](the-man-who-brought-a-goat/story.md) · [Prompt](the-man-who-brought-a-goat/prompt.md) · closest in the library: `the-gentlest-terror`
37. “And now Hero,” the villainess said as she stretched out her wings wide. “It’s time… to dine!”. “Wait, what?! Dine?”, “yes, dine. I thought I made that very clear in my invitation…”  
   `s0-028514` · [A Spoon for Supper](a-spoon-for-supper/story.md) · [Prompt](a-spoon-for-supper/prompt.md) · closest in the library: `the-chair-at-the-back`
38. A group of girls are at a sleepover when the full moon becomes visible through the clouds in the sky and one of them turns into a werewolf. However, instead of being a vicious and bloodthirsty monster, she's exactly the same as before, just as a wolfgirl.  
   `s0-027768` · [The Fitted Sheet](the-fitted-sheet/story.md) · [Prompt](the-fitted-sheet/prompt.md) · closest in the library: `within-sandwich-distance`
39. "So when you said that your curse would bind your arch-nemesis for all eternity..." Your companion holds up your hand to inspect the newly appeared magical wedding band on your ring finger. "Yeah, I didn't really think that would mean 'to me'."  
   `s0-018780` · [The Confiscated Chimney](the-confiscated-chimney/story.md) · [Prompt](the-confiscated-chimney/prompt.md) · closest in the library: `a-crown-in-the-bargain`
40. You're the maiden of the goddess of Death, sacrificed to her long ago when the god of Life didn't answer the town's prayers. People think you're suffering. In reality, you became the poor goddess' therapist. Who knew gods couldn't handle rejection like that.  
   `s0-007905` · [Flour in the Folds](flour-in-the-folds/story.md) · [Prompt](flour-in-the-folds/prompt.md) · closest in the library: `the-one-who-gets-tired`
41. You are a young Elf. You've just been awarded a scholarship at one of the most prestigious magic schools in all of the Nine Realms. The... Massachusetts Institute of Technology?  
   `s0-018846` · [Past the Apple Tree](past-the-apple-tree/story.md) · [Prompt](past-the-apple-tree/prompt.md) · closest in the library: `the-weight-of-falling-up-rune-shoes`
42. "A new follower! How pleased I am for your gifts and here I thought you mortals forgot me," the figure said as you looked on confused. You weren't religious but a mere history buff studying the greeks. Now you were the sole "follower" of a forgotten goddess standing before you.  
   `s0-038462` · [A Saucer on the Sill](a-saucer-on-the-sill/story.md) · [Prompt](a-saucer-on-the-sill/prompt.md) · closest in the library: `the-morning-her-hand-moved`
43. As a commoner, you are not allowed to learn magic. It is usually not strong among lowborn. A rebellious noblemage sees your potential where others dont. During one of his secret lessons you are told to hide in the secret passage and while hidden, a rival of your teacher arrives to kill him.  
   `s0-043965` · [The Stray Wire](the-stray-wire/story.md) · [Prompt](the-stray-wire/prompt.md) · closest in the library: `beneath-the-golden-stars`
44. An isekai where instead if just one person or class, the entire earth is transported and replaces the fantasy worlds moon  
   `s0-037218` · [When the Bells Ring](when-the-bells-ring/story.md) · [Prompt](when-the-bells-ring/prompt.md) · closest in the library: `tenth-world-lesson`
45. “O great demon, I have summoned you here today to–“ “No you didn’t. The young girl bleeding out on the pentagram did.”  
   `s0-037048` · [The Warden’s Cushion](the-wardens-cushion/story.md) · [Prompt](the-wardens-cushion/prompt.md) · closest in the library: `clerics-infernal-ex`
46. You are about to become a Supervillainess! Soon the world will pay and crumble in ruin! There's just uh...one problem. Your mother is a femme fatale. Your aunt is a femme fatale. Your grandmother is a femme fatale. Your SISTER is a femme fatale. You. Do. Not. Want. To. Be. A FEMME FATALE.  
   `s0-047482` · [A Proper Entrance](a-proper-entrance/story.md) · [Prompt](a-proper-entrance/prompt.md) · closest in the library: `the-warmest-person-in-the-room`
47. “Why is the magic sword so cheap?”  
   `s0-047165` · [The Crooked Door](the-crooked-door/story.md) · [Prompt](the-crooked-door/prompt.md) · closest in the library: `the-place-laid-for-her`
48. ”So…you peasants actually want me to terrorize your village?” “Yes. Without all those heroes paying for supplies, lodgings, and resurrection spells since the last monster was defeated the village’s economy has tanked.”  
   `s0-008622` · [A Door for the Quarry](a-door-for-the-quarry/story.md) · [Prompt](a-door-for-the-quarry/prompt.md) · closest in the library: `the-funny-part`
49. There once was a legendary mage whose lack of a max mana cap allowed for slow but powerful spells that laid waste upon the land. After the unification of the races, their leaders have come to negotiate with the living catastrophe who hasn't cast a spell in centuries.  
   `s0-019231` · [The Minute Before the Evening Bell](the-minute-before-the-evening-bell/story.md) · [Prompt](the-minute-before-the-evening-bell/prompt.md) · closest in the library: `beneath-the-golden-stars`
50. You're training to be a warrior, a knight for the royal army, but one day you get hit by a runaway carriage, and you wake up in a strange, magic-less, modern world full of technology. With no way to get home and no use for a swordsman in this world, you have to find a way to fit in.  
   `s0-044672` · [The Pocket Egg](the-pocket-egg/story.md) · [Prompt](the-pocket-egg/prompt.md) · closest in the library: `where-it-hurts`
51. The dark sorceress has been forced into hiding as she recovers from her injuries. Playing the part of a traveller, she collapses in a small village and is taken in by the blacksmith. She falls for him, but the situation is complex...hes an army vet who lost 2 brothers and a leg to her legion  
   `s0-006227` · [A Tuesday Owed](a-tuesday-owed/story.md) · [Prompt](a-tuesday-owed/prompt.md) · closest in the library: `silver-gown`
52. An older more experienced cat, instructs the new family kitten on the nuances of living with humans.  
   `s0-031874` · [Until He Puts Down the Dish Towel](until-he-puts-down-the-dish-towel/story.md) · [Prompt](until-he-puts-down-the-dish-towel/prompt.md) · closest in the library: `the-rule-between-courses`
53. In the largest, most prestigious magical school in the country you are it's top healer. You're making your rounds and teaching your apprentice the MANY stupid and dangerous ways students manage to injure themselves.  
   `s0-043456` · [A Shoe on the Headmaster’s Speech](a-shoe-on-the-headmasters-speech/story.md) · [Prompt](a-shoe-on-the-headmasters-speech/prompt.md) · closest in the library: `the-thousandth-fall`
54. Medieval witches learn how to bring back items from the future. Now things like denim, t-shirts, sneakers, etc. are worn by royals and nobles as rare and exotic status symbols. You are one such noble (or royal) and you are determined to one-up your rivals at whatever the cost  
   `s0-047420` · [The Gap in the Gold Stitching](the-gap-in-the-gold-stitching/story.md) · [Prompt](the-gap-in-the-gold-stitching/prompt.md) · closest in the library: `the-town-beneath-the-dance`
55. A vampire commissions you to paint a portrait of her, she's spent centuries wanting to know how she looks.  
   `s0-003848` · [A Little Crooked](a-little-crooked/story.md) · [Prompt](a-little-crooked/prompt.md) · closest in the library: `the-painted-dead`
56. The princess was secretly never a damsel in distress. She just didn't want to hurt anyone with her powerful magic...One day, however somebody has gone too far and now that villain will see why that princess never defends herself...  
   `s0-047385` · [A Chair Beneath the Window](a-chair-beneath-the-window/story.md) · [Prompt](a-chair-beneath-the-window/prompt.md) · closest in the library: `four-crowns-in-hiding`
57. "What did you expect? That someone could spend a lifetime fighting monsters and tyrants in another world and just go back to acting anything like their teenage self when their soul returns to their teenage body on earth?"  
   `s0-029019` · [The Whole Tin](the-whole-tin/story.md) · [Prompt](the-whole-tin/prompt.md) · closest in the library: `the-funny-part`
58. The hero sacrifices herself during the final battle by jumping in front of an incoming attack towards one of her friends. After waking up from their coma, they discover the kingdom is now a utopia. The Dark Wizard has done a better job of running things than any previous royalty.  
   `s0-047098` · [Come Back with Both](come-back-with-both/story.md) · [Prompt](come-back-with-both/prompt.md) · closest in the library: `what-the-gates-keep`
59. “Contest winners will fight the dragon holding the princess in order of placement. Her rescuer will marry her and become a prince of the realm.” You never thought they’d get to you, #149.  
   `s0-016482` · [The Second Note](the-second-note/story.md) · [Prompt](the-second-note/prompt.md) · closest in the library: `the-gentlest-terror`
60. You have spent the last several thousand years trapped in a cell at the bottom of an old temple built by a long forgotten city-state, alone; so it's a surprise when a team of explorers accidentally dig into the chamber.  
   `s0-008240` · [The Soup Thief](the-soup-thief/story.md) · [Prompt](the-soup-thief/prompt.md) · closest in the library: `the-morning-her-hand-moved`
61. She was always the right girl for him. He was always the right guy for her. They just never got their time right. Fortunately they're both immortal. It's been 400 years.  
   `s0-041861` · [The Spanner Drawer](the-spanner-drawer/story.md) · [Prompt](the-spanner-drawer/prompt.md) · closest in the library: `the-unopened-ring`
62. Whenever a girl comes of age, she becomes aware of the secret psychic bond all women share; an ability they have kept secret from men for millennia. On your 16th birthday, you become the first boy in history to connect to the "hidden voice"  
   `s0-021598` · [One Washer](one-washer/story.md) · [Prompt](one-washer/prompt.md) · closest in the library: `the-night-she-knew`
63. Both your parents want you to take over their respective family businesses. Unfortunately you have no interest in taking up a holy blade nor leading infernal armies to conquer the mortal realms, you would much rather be a cook  
   `s0-037152` · [The Good Iron Latch](the-good-iron-latch/story.md) · [Prompt](the-good-iron-latch/prompt.md) · closest in the library: `a-life-of-her-own`
64. She specializes in snow and ice magic. She enchanted beavers to help build her cabin. Her familiar is a fierce goose. Her pointy hat is actually a toque. And she tries to add maple syrup to ALL her potions. It's the Canadian witch!  
   `s0-009195` · [Straight Ice](straight-ice/story.md) · [Prompt](straight-ice/prompt.md) · closest in the library: `the-final-familiar`
65. The princess ran away to become an adventurer. Years later, she heard news that “the kidnapped princess” was rescued. What!? Should she reveal herself, or sit back as the imposter does what they pleases?  
   `s0-047504` · [A Third Penny for the Bells](a-third-penny-for-the-bells/story.md) · [Prompt](a-third-penny-for-the-bells/prompt.md) · closest in the library: `an-unreasonable-detour`
66. The cute girl on the subway can’t seem to stop staring at you! This would be great, except that her clothes are several centuries out of date, no one else seems to be able to see her, and you haven’t seen her blink. Not even once.  
   `s0-008723` · [Across the Aisle](across-the-aisle/story.md) · [Prompt](across-the-aisle/prompt.md) · closest in the library: `a-little-more-room`
67. You've always attributed your dreams of being the Demon Queen's lover as the result of too much anime and games. But you're pretty sure that's her staring at you from the cafe's entrance. And she's making a beeline for your table.  
   `s0-036668` · [A Corner of Toast](a-corner-of-toast/story.md) · [Prompt](a-corner-of-toast/prompt.md) · closest in the library: `the-ring-between-lives`
68. As a child you lived on the outskirts of town on the edge a large forest. Your only friend was a girl with strange eyes who claimed to live in the forest. After you moved your house was empty for years. Now, as an adult, you decide to visit your childhood home and try to find that girl.  
   `s0-051751` · [The Blue-Wool Key](the-blue-wool-key/story.md) · [Prompt](the-blue-wool-key/prompt.md) · closest in the library: `the-bed-by-the-wall`
69. The Goddess of the Hunt wanders the forest in search of prey, only to find the God of the Forge working his products in the middle of a clearing, away from his usual workplace. However, instead of finding blades, spears and the arms of men, she finds bows, traps and steel nets.  
   `s0-038495` · [Two Bowls by the Hearth](two-bowls-by-the-hearth/story.md) · [Prompt](two-bowls-by-the-hearth/prompt.md) · closest in the library: `the-way-around`
70. “My rules are simple, Little One. Never tread upon the burning sands, for the Maw is waiting, and ever hungry. Stay away from the Puppet Mistress, lest you become part of her collection. And should you ever hear the babbling brook fall silent, you run child, you run as fast as you can.”  
   `s0-052891` · [Boots on Pegs](boots-on-pegs/story.md) · [Prompt](boots-on-pegs/prompt.md) · closest in the library: `the-wolves-kept-watch`
71. There's two kinds of magical disfigurement. One is trollification, where your magic has gone so utterly WRONG that your body shifts into grotesque shapes just to survive it. It's nasty, but it's usually fixable. The other is Elvenification, which is permanent because you can't fix 'perfection'  
   `s0-047391` · [A Pinch for the Parson](a-pinch-for-the-parson/story.md) · [Prompt](a-pinch-for-the-parson/prompt.md) · closest in the library: `the-wrong-side-of-the-part`
72. King Midas has finally fallen in love with someone who is immune to his curse: Medusa. And he is immune to hers. However, things aren't going as planned at the royal wedding.  
   `s0-041908` · [Two Figs on a Cushion](two-figs-on-a-cushion/story.md) · [Prompt](two-figs-on-a-cushion/prompt.md) · closest in the library: `late-for-dinner`
73. The princess has tried everything. Running away at midnight, locking herself away in towers, provoking the curses of witches, even faking her own death with a poisoned apple. Nothing worked. That handsome prince still won't leave her alone.  
   `s0-046765` · [Six Inches of Oak](six-inches-of-oak/story.md) · [Prompt](six-inches-of-oak/prompt.md) · closest in the library: `the-queen-they-knew`
74. When a person dies, their spirit gets trapped into their most beloved object, granting magical powers to whoever finds it. While cleaning your great-grandma's house, you found her long-lost amulet. An elderly, sweet voice echoes through the empty corridors: "Who wants lasagnas?"  
   `s0-038361` · [Everybody Likes a Corner](everybody-likes-a-corner/story.md) · [Prompt](everybody-likes-a-corner/prompt.md) · closest in the library: `the-painted-dead`
75. A magical sword once existed, but its powers were too great and was destroyed. A couple of weeks ago, a scrap piece of it bearing its powers was thrown into a recycling bin destined for a factory for repurposing.  
   `s0-036864` · [A Fistful of Cutlery](a-fistful-of-cutlery/story.md) · [Prompt](a-fistful-of-cutlery/prompt.md) · closest in the library: `feast-of-the-noble-blades`
76. Tell me abou how Valhalla has changed over the centuries, with the influx of warriors from modern wars.  
   `s0-039542` · [The First Trench in the Turnips](the-first-trench-in-the-turnips/story.md) · [Prompt](the-first-trench-in-the-turnips/prompt.md) · closest in the library: `the-count-was-131072`
77. Being an orc living in an elvish village isn't as bad as you would think, but stereotypes run deep, and it's almost weekly when another elf wants to fight you because they have something prove. You're a librarian for gods sake!  
   `s0-027812` · [A Paid Half Day](a-paid-half-day/story.md) · [Prompt](a-paid-half-day/prompt.md) · closest in the library: `elven-in-laws`
78. You live on an unforgiving desert planet dominated by 3 suns. Major cities are built inside giant desert flowers that close at night. No flower lives forever. Citizens of a city partake in a lottery and those chosen must venture into the harsh desert to find a new home before the old one dies.  
   `s0-037658` · [The Good Shears](the-good-shears/story.md) · [Prompt](the-good-shears/prompt.md) · closest in the library: `roads-under-impossible-stars`
79. The first born child inherits the King’s magical power. But when the King’s first child is born nothing happens. Now the whole kingdom, especially the enraged Queen, is looking for the real first born child of the King’s many secret affairs.  
   `s0-025899` · [Two Neat Brass Staples](two-neat-brass-staples/story.md) · [Prompt](two-neat-brass-staples/prompt.md) · closest in the library: `the-vacant-throne`
80. Every witch has a chosen defender. The choice is subconscious, and a mark appears on their chosen one. While it's usually a lover, You are your sister's chosen defender... and right now she's in trouble. You might not be magic, but you've got a shotgun and a bad attitude. God help them.  
   `s0-007446` · [A Hand’s Width](a-hands-width/story.md) · [Prompt](a-hands-width/prompt.md) · closest in the library: `a-curse-before-breakfast`
81. You have been a wizard for 350 years but your apprentice still surprises you. You laughed at her pink fireball and the green one too. The invisible one suddenly made you much more serious.  
   `s0-009054` · [The Copper Trout](the-copper-trout/story.md) · [Prompt](the-copper-trout/prompt.md) · closest in the library: `the-weight-of-falling-up-rune-shoes`
82. A young witch makes a blood bond with a childhood friend. They eventually move away from one another. In their adult life the witch is killed and all their power is transferred to their estranged friend. The witch’s coven is trying to locate the friend to bring them into the fold.  
   `s0-037520` · [Changing Room Four](changing-room-four/story.md) · [Prompt](changing-room-four/prompt.md) · closest in the library: `the-final-familiar`
83. A portal from alternative Earth, where magic exists, open to ours with one purpose - invasion. However, the power-hungry warlords and mages have greatly relied on magic and face unexpected resistance when modern Earth responds with its full arsenal, ranging from conventional to CBRN-weaponry  
   `s0-015272` · [Against the Timetable](against-the-timetable/story.md) · [Prompt](against-the-timetable/prompt.md) · closest in the library: `beneath-the-golden-stars`
84. You are in a city that has been besieged for as long as anyone can remember.  
   `s0-039519` · [Fourteen Tallow Street](fourteen-tallow-street/story.md) · [Prompt](fourteen-tallow-street/prompt.md) · closest in the library: `eleven-hours-at-the-gates`
85. You are a valkyrie and Odin charges you with retrieving what he calls the fiercest warrior that ever lived. When you arrive at your destination you are surprised to find yourself in a small room in some old nursing home. In front of you is the fiercest warrior; a little old lady.  
   `s0-018008` · [Along the Top](along-the-top/story.md) · [Prompt](along-the-top/prompt.md) · closest in the library: `the-astral-valkyrie`
86. "Join a convent? No, dear child, that's down the road. We are a coven. But since you're here ... would you like to come in?"  
   `s0-019840` · [Good Shoes for the Convent](good-shoes-for-the-convent/story.md) · [Prompt](good-shoes-for-the-convent/prompt.md) · closest in the library: `faith-and-demon`
87. The long-lost prince has finally been found! The problem is, they were raised by bandit clans, and is brought to the royal family in chains after a botched raid.  
   `s0-027776` · [A Little Hollow in the Saddle](a-little-hollow-in-the-saddle/story.md) · [Prompt](a-little-hollow-in-the-saddle/prompt.md) · closest in the library: `the-gentlest-terror`
88. Demons are one of the most feared races because of their unstoppable explosive rage and raw magical power but outside of battle they tend to be depressed and sleepy and your girlfriend is no exception!  
   `s0-045984` · [Mind the Third Bracket](mind-the-third-bracket/story.md) · [Prompt](mind-the-third-bracket/prompt.md) · closest in the library: `life-with-a-girlfriend-with-shrinking-powers`
89. The demon possessed the frail little girl. The creature was horrified to learn it wasn't the first and that the girl would never allow anyone to leave.  
   `s0-041488` · [Put the Lid on Loose](put-the-lid-on-loose/story.md) · [Prompt](put-the-lid-on-loose/prompt.md) · closest in the library: `the-vacant-throne`
90. You are a well-known smuggler, brought before the king in chains. "I am told that you can smuggle anything in or out of the kingdom," the king says. "I have precious cargo that must make it out of the kingdom," he continues, gesturing to the young crown prince.  
   `s0-008698` · [A Turn at the Quarry](a-turn-at-the-quarry/story.md) · [Prompt](a-turn-at-the-quarry/prompt.md) · closest in the library: `strength-of-ten`
91. There's a girl who knocks on your door at exactly 9pm on every full moon, expecting sweets. It's been more than ten years and she's never aged a day.  
   `s0-028862` · [The Cold Side of the Pillow](the-cold-side-of-the-pillow/story.md) · [Prompt](the-cold-side-of-the-pillow/prompt.md) · closest in the library: `the-moon-before-its-time`
92. A dog is cursed by a witch to transform into a human for an hour each night. The dog has a human body but keeps it's dog mind. It likes to walk around the city as a human and do human things.  
   `s0-002354` · [Up to Seven](up-to-seven/story.md) · [Prompt](up-to-seven/prompt.md) · closest in the library: `ultimate-evil-dog`
93. 'Whosoever pulls the sword from the stone shall be crowned queen of the realm,' the legend said. Shame the legend never thought to mention the 'stone' was a 200-foot colossus that's killed everyone who has challenged it.  
   `s0-035313` · [A Little While](a-little-while/story.md) · [Prompt](a-little-while/prompt.md) · closest in the library: `the-vacant-throne`
94. While your colleagues are fixated on magical items and artifacts, you’ve been quietly collecting all the deeds of ownership for the ruins and dungeons you clear.  
   `s0-035576` · [The Tin Behind the Flour Bin](the-tin-behind-the-flour-bin/story.md) · [Prompt](the-tin-behind-the-flour-bin/prompt.md) · closest in the library: `a-reasonable-declaration`
95. A year ago the Dragons returned, the world finally having warmed up enough to keep them from freezing to death, and with them have returned the Fae and all the magic; which is replacing technology quickly. You've quit your mundane job, and today you've set off on your first-ever Quest.  
   `s0-003568` · [The Glassworks on Mercer](the-glassworks-on-mercer/story.md) · [Prompt](the-glassworks-on-mercer/prompt.md) · closest in the library: `the-tune-she-kept`
96. An ancient magic golem awakens to find a sentient android has been exploring the ruins it inhabits. After some early translation issues, the two start to form an interesting friendship.  
   `s0-045819` · [Mind the Step](mind-the-step/story.md) · [Prompt](mind-the-step/prompt.md) · closest in the library: `what-she-remembered-of-peace`
97. Feudal Japan. A village boy fell in love with the great Shogun's daughter. Now a man, he has been training in secret for over a decade. He is poor and the samurai forbid villagers to carry weapons, but he's forged his own sword out of the finest steel he has been able to collect.  
   `s0-051443` · [The Price in Eggs](the-price-in-eggs/story.md) · [Prompt](the-price-in-eggs/prompt.md) · closest in the library: `the-unfinished-sunset`
98. For every 'long live the queen', she gets one day of immortality. After hundreds of years, the rebels are hunting down the last loyalists to the crown to finally end her reign.  
   `s0-037039` · [The Recorder’s Spare Stool](the-recorders-spare-stool/story.md) · [Prompt](the-recorders-spare-stool/prompt.md) · closest in the library: `the-unopened-ring`
99. : Wandering around a graveyard you find a grave of a young woman, 1891-1907. Out of some sense of romance you decide to leave her flowers. You do it again. Leaving her flowers at times becomes your routine, until one night, there is a girl sitting on the grave. She is asking for you to stop.  
   `s0-042217` · [The Pensive Chicken](the-pensive-chicken/story.md) · [Prompt](the-pensive-chicken/prompt.md) · closest in the library: `the-painted-dead`
100. The Hero blessed by the God's had arrived at the Demon lords castle, ready to free the princess. But when he entered, he found the two of them sitting on a couch with tea. The Princess and Demon lord are actually siblings that have been scamming the world for decades.  
   `s0-028096` · [Arrows on the Stairs](arrows-on-the-stairs/story.md) · [Prompt](arrows-on-the-stairs/prompt.md) · closest in the library: `what-the-gates-keep`
101. As they slew the djinn they were cursed with immortality, but not before its molten blood consumed all but their bones.  
   `s0-039869` · [A Lick of the Salt](a-lick-of-the-salt/story.md) · [Prompt](a-lick-of-the-salt/prompt.md) · closest in the library: `young-immortals`
102. As you study magic, you wonder why spells have words. How does a made up language control a primordial force? As you search for answers, you discover the secret council. And now you cannot shake the feeling that you are being watched.  
   `s0-047427` · [Admit by the West Stair](admit-by-the-west-stair/story.md) · [Prompt](admit-by-the-west-stair/prompt.md) · closest in the library: `the-town-beneath-the-dance`
103. Lugging your bag of homemade cosmetics to sell, you ring the doorbell of the most grandiose mansion on the block. Maybe the woman of the house would be interested in some of the makeup you have! As the front door opens, you see the house butler eye you curiously. "Are you here for the job?"  
   `s0-047550` · [Anything in a Plum?](anything-in-a-plum/story.md) · [Prompt](anything-in-a-plum/prompt.md) · closest in the library: `what-the-town-owed-her`
104. Your little sister thinks there's a monster in the house. The giant demon with horns and claws standing beside her looks just as scared as her, and agrees.  
   `s0-044781` · [The First Landing](the-first-landing/story.md) · [Prompt](the-first-landing/prompt.md) · closest in the library: `the-shadow-girls-promise`
105. with the dull clank of rusted armor, you crawl from your crypt to meet your new master. Only to sigh and pinch the nonexistent bridge of your nose as you see a wide eyed young girl holding a black book. Tears streak her face. "I need you to help me find my daddy" she sniffles. You groan.  
   `s0-016517` · [The Rosemary Hole](the-rosemary-hole/story.md) · [Prompt](the-rosemary-hole/prompt.md) · closest in the library: `the-last-monster`
106. There are only 13 witches in the entire world. Someone managed to anger all of them.  
   `s0-008784` · [Good and Black](good-and-black/story.md) · [Prompt](good-and-black/prompt.md) · closest in the library: `the-final-familiar`
107. After 10000 years of slumber, the fair folk have recharged their magic and is ready to take revenge on the human race. However we're not throwing stones at them anymore.  
   `s0-039850` · [Room in the Toe](room-in-the-toe/story.md) · [Prompt](room-in-the-toe/prompt.md) · closest in the library: `the-moon-before-its-time`
108. It is 2AM and you are walking home from a night out, the cold crisp winter air rushes around you, and as you gaze upwards at the sky you see the stars of Orion's Belt wink out of existance, one by one.  
   `s0-013790` · [The Crooked Belt](the-crooked-belt/story.md) · [Prompt](the-crooked-belt/prompt.md) · closest in the library: `the-star-that-followed-the-bells`
109. A beautiful enchanter(ress) is ruling the land and has all inhabitants under her spell. You're immune but don't know it because you are madly in love with them.  
   `s0-013415` · [Seven on a Cushion](seven-on-a-cushion/story.md) · [Prompt](seven-on-a-cushion/prompt.md) · closest in the library: `a-note-of-spite`
110. You have sent your daughters to the same prestigious dance academy for the past 12 years, only now it becomes apparent that they have been trained as ninja assassins, not ballerinas.  
   `s0-051928` · [Another Lap](another-lap/story.md) · [Prompt](another-lap/prompt.md) · closest in the library: `three-heartbeats`
111. When the princess was young a baby dragon imprinted on her. He has always been very protective of her. When she was little it was adorable, but now it's becoming an issue.  
   `s0-052062` · [The Goose Ate His Breakfast](the-goose-ate-his-breakfast/story.md) · [Prompt](the-goose-ate-his-breakfast/prompt.md) · closest in the library: `the-gentlest-terror`
112. You are an experienced wizard, have mastered the arts of alchemy, magic, the summoning of beasts and many other arcane schools. But now you have a problem you can't deal with: Your young apprentice isn't focused, and she seems to have a crush on you.  
   `s0-022697` · [The Test Stitch](the-test-stitch/story.md) · [Prompt](the-test-stitch/prompt.md) · closest in the library: `a-lock-on-the-inside`
113. The {System} gives every person a {Class} and a {Quest}. When your day came you saw your quest was, {Overthrow the Tyrant King and save your kingdom.} To do that, you thought you would be a legendary warrior, or a great mage but when you checked the class all it said was {Interviewer}  
   `s0-019443` · [A Penny per Sack](a-penny-per-sack/story.md) · [Prompt](a-penny-per-sack/prompt.md) · closest in the library: `magical-girl-pr`
114. A classically-trained sorcerer and a self-taught sorcerer face off in battle. Neither can fathom how the other's magic works.  
   `s0-047725` · [The Bad Chair](the-bad-chair/story.md) · [Prompt](the-bad-chair/prompt.md) · closest in the library: `the-gutter-school`
115. Every young mage must summon a familiar from another realm. Most wish for something like a Dragon or a Griffin. Everyone laughed at yours, saying it was too small and cute to be powerful. Little did they know, you had summoned an S-Class creature, the mighty Honey Badger.  
   `s0-028436` · [Half My Lunch](half-my-lunch/story.md) · [Prompt](half-my-lunch/prompt.md) · closest in the library: `the-bass-part`
116. To a young woman facing execution for a crime she didn’t commit, a group of government scientists offer up an ultimatum: allow them to give her memories to an AI. Desperate, she agrees, and she’s hooked up to the machine. She wakes up looking at her own limp body to realize she‘s become the AI.  
   `s0-006317` · [Two Clicks and a Squeak](two-clicks-and-a-squeak/story.md) · [Prompt](two-clicks-and-a-squeak/prompt.md) · closest in the library: `self-reflection`
117. You're a dragon who enjoys living a peaceful life away from humans when one day, a princess shows up asking you to "kidnap" her so she doesn't have to get married.  
   `s0-042959` · [Wool on the Junipers](wool-on-the-junipers/story.md) · [Prompt](wool-on-the-junipers/prompt.md) · closest in the library: `save-that-dragon`
118. Any time you enter a closet or other small space, you have a chance of being transported to a whimsical magical kingdom where you have adventures that last years, but you always return at the exact moment you left. It's a gigantic pain in the neck, and you're completely fed up with it.  
   `s0-047140` · [Minister for Small Doors](minister-for-small-doors/story.md) · [Prompt](minister-for-small-doors/prompt.md) · closest in the library: `where-sleep-takes-you`
119. Magic is in the process of being rediscovered. You have just found a protection enchantment that sounds suspiciously like, "Hold My Beer."  
   `s0-002975` · [Wilf Owes Me a Glass](wilf-owes-me-a-glass/story.md) · [Prompt](wilf-owes-me-a-glass/prompt.md) · closest in the library: `a-note-of-spite`
120. A tiny portion of the population are born as sorcerers, able to naturally manipulate magic like as easy as breathing. There is a strict set of laws all sorcerers must follow to protect themselves and others, chief among which is the law that a sorcerer cannot have a child with another sorcerer  
   `s0-017159` · [The Blue Cup](the-blue-cup/story.md) · [Prompt](the-blue-cup/prompt.md) · closest in the library: `the-weight-of-here`
121. The king' daughter has died, so they ask you to secretly track down the necromancer in the wildlands to ask them to resurrect her in exchange for being un-banished from the kingdom. After many months you found them and made the offer, but they outright refused it.  
   `s0-037228` · [Half the Cherries](half-the-cherries/story.md) · [Prompt](half-the-cherries/prompt.md) · closest in the library: `the-queen-they-knew`
122. You are a blacksmith and swordsmith, who specializes in making magic swords that aid Knights and heroes alike in battle; granting abilities like healing, luck, or invulnerability against magic. One day a knight commissions you to make a sword that will guarantee he’ll loose.  
   `s0-036489` · [A Button in the Dirt](a-button-in-the-dirt/story.md) · [Prompt](a-button-in-the-dirt/prompt.md) · closest in the library: `the-last-thing-i-could-fix`
123. It turned out that the Princess wasn't actually kidnapped. She was hired, because she was an architect, and the Dragon wanted to renovate his lair.  
   `s0-024701` · [The Pantry Vent](the-pantry-vent/story.md) · [Prompt](the-pantry-vent/prompt.md) · closest in the library: `save-that-dragon`
124. You were shocked to find out that the cute tavern keeper at the local inn was in fact the Dark Lady in disguise. Turns out that she often snuck out because her cultists were getting on her nerves.  
   `s0-037378` · [A Table Set for Ten](a-table-set-for-ten/story.md) · [Prompt](a-table-set-for-ten/prompt.md) · closest in the library: `the-greatest-conquest`
125. The Solar system is a machine built by an ancient race, a prison meant to restrict the one in its center. After billions of years, the machine is breaking down and its prisoner is gaining their powers back. The Sun awakens.  
   `s0-015153` · [The Little Branching Line](the-little-branching-line/story.md) · [Prompt](the-little-branching-line/prompt.md) · closest in the library: `where-the-sun-is-afraid`
126. You are an adventurer who stops to rest at a small snowy village. The townspeople regale you with stories about an ice witch who turns people into frozen statues. You journey to the mountain to deal with the witch. You find that she is just a misunderstood artist making ice sculptures.  
   `s0-018212` · [Which Foot](which-foot/story.md) · [Prompt](which-foot/prompt.md) · closest in the library: `the-bride-who-came-back`
127. Two immortals have been duking it out for god knows how long and only now have they realised they have been fighting in the middle of a city  
   `s0-047689` · [The Length of a Sword Stroke](the-length-of-a-sword-stroke/story.md) · [Prompt](the-length-of-a-sword-stroke/prompt.md) · closest in the library: `young-immortals`
128. You work at the adventurers guild and your job is probably the hardest of all jobs. You have to talk some sense into the beginners who think that they don't need good weapons and armors against goblins and other weak monsters.  
   `s0-014852` · [The Price of a Chinstrap](the-price-of-a-chinstrap/story.md) · [Prompt](the-price-of-a-chinstrap/prompt.md) · closest in the library: `after-the-party`
129. A hobo finds a woman on the ledge of a bridge crossing a deep valley  
   `s0-029738` · [The Leg of His R](the-leg-of-his-r/story.md) · [Prompt](the-leg-of-his-r/prompt.md) · closest in the library: `silver-gown`
130. You’re a powerful dragon on the high reaches of the mountain, one day, a bruised princess with a bloody sword stumbles into your keep, to your surprise, she starts flirting.  
   `s0-019478` · [The Dragon, Up](the-dragon-up/story.md) · [Prompt](the-dragon-up/prompt.md) · closest in the library: `the-gentlest-terror`
131. I (78, F) am a witch, was paid by a princess to cast a True Love Spell on her to save her from an arranged marriage...The spell might put her in a coma or turn her into a beast, WIBTA if I do it?  
   `s0-029172` · [The Pear Knife](the-pear-knife/story.md) · [Prompt](the-pear-knife/prompt.md) · closest in the library: `the-final-familiar`
132. Every 500 years the magicians open the portal to this world and announce that they are accepting applications for apprentices. This time, no one is interested. Modern technology is much easier than complex spells with obscure ingredients.  
   `s0-025832` · [More, Since the Wires](more-since-the-wires/story.md) · [Prompt](more-since-the-wires/prompt.md) · closest in the library: `the-weight-of-falling-up-rune-shoes`
133. “She’s got piles of gold and treasure and has never once paid any taxes! I’ll be blunt—If you don’t do your job and conduct the audit, I’m going to have to let you go.” “…but she’s a dragon!”  
   `s0-047498` · [The Spare Stool](the-spare-stool/story.md) · [Prompt](the-spare-stool/prompt.md) · closest in the library: `the-gentlest-terror`
134. A crazed astronomer undergoes a quest to shut down the entire state's power grid, in an effort to force the population to behold, for the first time, the beauty of a starry night sky.  
   `s0-003263` · [Allow for Gasp](allow-for-gasp/story.md) · [Prompt](allow-for-gasp/prompt.md) · closest in the library: `new-eden-moon`
135. When someone is knighted, they get to bond with one of a variety of magical beasts to protect the kingdom. You, the youngest knight, come to bond with an unlikely creature.  
   `s0-036859` · [Six Little Stockings](six-little-stockings/story.md) · [Prompt](six-little-stockings/prompt.md) · closest in the library: `the-unoffered-hand`
136. The brave sir knight has slain the dragon and rescued the princess. In return the knight asks for her hand in marriage. The princess must now awkwardly explain to the knight that while she is grateful for being rescued, she jousts for the other team.  
   `s0-050022` · [A Goose with a Ribbon](a-goose-with-a-ribbon/story.md) · [Prompt](a-goose-with-a-ribbon/prompt.md) · closest in the library: `an-unreasonable-detour`
137. you are a powerful warlock that has retired to raise your daughter everything's been going well that is until a couple of her classmates try to sacrifice her after reading about a 'dark spell' online, you've decided to show them what real black magic looks like  
   `s0-046938` · [Every Key Was Up](every-key-was-up/story.md) · [Prompt](every-key-was-up/prompt.md) · closest in the library: `the-final-familiar`
138. Every kingdom's princess must select someone to serve as her personal knight for the rest of their lives. You, a regular soldier in the army, have been hand-picked by the princess of the dragon kingdom, the most hated in all the land.  
   `s0-013989` · [A Full Bucket](a-full-bucket/story.md) · [Prompt](a-full-bucket/prompt.md) · closest in the library: `the-gentlest-terror`
139. As an adventurer, you have a crippling obsessive need to make use of EVERYTHING a monster leaves behind, lest you enter a period of deep self-reflection over the wasted value and what could have been.  
   `s0-036013` · [The Lip-Grease Crock](the-lip-grease-crock/story.md) · [Prompt](the-lip-grease-crock/prompt.md) · closest in the library: `the-devourers-table`
140. Being raised by dragons, you've never really seen anybody your size. Naturally, you're very excited to have found this person wandering the forest, even if your "mother" isn't.  
   `s0-036341` · [Somebody Who Could Have Worn My Boots](somebody-who-could-have-worn-my-boots/story.md) · [Prompt](somebody-who-could-have-worn-my-boots/prompt.md) · closest in the library: `the-gentlest-terror`
141. "They mass-slaughter this organism called "flowers" and give the bound mass of corpses to their desired mate as a courting ritual, possibly as proof of ability. Truly fascinating."  
   `s0-031518` · [Better in the Hand](better-in-the-hand/story.md) · [Prompt](better-in-the-hand/prompt.md) · closest in the library: `every-flower-she-knew`
142. A dragon that's the absolute worst at being a dragon gets the aid of a princess fed up with the constant courtship. She relaxes in its tower, coaching the dragon as knights and warriors from all over attempt to free her.  
   `s0-005978` · [If You Feel Like It](if-you-feel-like-it/story.md) · [Prompt](if-you-feel-like-it/prompt.md) · closest in the library: `the-gentlest-terror`
143. For a thousand years, mages have imbued wands with their power. They have enchanted rings, amulets, swords, staves, armor, and all manner of shining bauble. However, to your knowledge, you are the first to use... a pocket watch. Why? Well, frankly, you just thought it would be neat.  
   `s0-047358` · [The First Note](the-first-note/story.md) · [Prompt](the-first-note/prompt.md) · closest in the library: `the-trouble-with-tuesdays`
144. Several decades ago a man turned into a monster. It was given land. Maidens were 'sacrificed' to him. He's not sure why. They set up a town. Heroes came and stayed as many women wanted romance. An ambitious prince comes to slay it and is surprised to find prosperity instead of doom.  
   `s0-047290` · [The Bench Outside the Cave](the-bench-outside-the-cave/story.md) · [Prompt](the-bench-outside-the-cave/prompt.md) · closest in the library: `what-the-gates-keep`
145. Legends tell of the Elder race who utilized strange "technologies" instead of magic. As hordes of brutal killers invade from the north, a young elf heads off to search for ancient ruins, looking for humans...  
   `s0-041038` · [The Heavy End](the-heavy-end/story.md) · [Prompt](the-heavy-end/prompt.md) · closest in the library: `the-house-beneath-the-horns`
146. Your ancestor the king had the witch bricked up alive in the dungeons, and for years local legend said you could hear her scratching on the walls at night. Now the walls have been torn down, and for the first time people can see what she wrote...  
   `s0-027335` · [The Bottom Course](the-bottom-course/story.md) · [Prompt](the-bottom-course/prompt.md) · closest in the library: `what-the-town-owed-her`
147. You, a very old but very attractive vampire, have finally decided to settle down with the girl of your dreams. There’s only one problem. No one knows you’re a vampire, and she wants a church wedding.  
   `s0-015484` · [By the Door](by-the-door/story.md) · [Prompt](by-the-door/prompt.md) · closest in the library: `the-ring-between-lives`
148. A wizard finds an artifact of ancient times. "Robot", he thinks they called it. It has a humanoid shape, so he decides to turn it into a golem servant. It works...a little *too* well.  
   `s0-008763` · [The Baker’s Back-Door Latch](the-bakers-back-door-latch/story.md) · [Prompt](the-bakers-back-door-latch/prompt.md) · closest in the library: `a-single-grain`
149. After saving a deer from drowing, the forest guardian gives you access to a secret grove, hidden from mortal eyes. For every hour you spend there, three days pass outside. You age only for the time you spend in the grove.  
   `s0-038160` · [Two Pieces of Cake](two-pieces-of-cake/story.md) · [Prompt](two-pieces-of-cake/prompt.md) · closest in the library: `the-house-beneath-the-horns`
150. Two immortals meet and fall in love. Neither of them are aware of the other's immortality and the years are flying by...  
   `s0-021394` · [Double Knots](double-knots/story.md) · [Prompt](double-knots/prompt.md) · closest in the library: `head-priests-in-love`
151. A witch asks people to bring her an object and she will grant you a desire of equal or less value to it. When you bring her a rock from your backyard, she stares at you with wide eyes and asks "Where did you find this?"  
   `s0-005719` · [The End by the House](the-end-by-the-house/story.md) · [Prompt](the-end-by-the-house/prompt.md) · closest in the library: `the-town-beneath-the-dance`
152. You've lived through countless battles and wars, gaining the title of the dancing sword saint for your powers to control countless floating blades. But those days are in the past, and you've found a fun hobby in cooking.  
   `s0-005376` · [The Supper Rush Came Early](the-supper-rush-came-early/story.md) · [Prompt](the-supper-rush-came-early/prompt.md) · closest in the library: `the-devourers-table`
153. A king decides that to avoid war a marriage deal is needed, But the other king is unwilling to give up his young daughter for marriage to a man almost his own age, even so both kingdoms agree, that faithful day of the marriage union he shows up to marry the king himself.  
   `s0-007799` · [The Crown He Wore to Dance](the-crown-he-wore-to-dance/story.md) · [Prompt](the-crown-he-wore-to-dance/prompt.md) · closest in the library: `strength-of-ten`
154. "What's your name?" he asked. That's a very bad question, since your mother gave you an entire spell as a name. Unfortunately for them, you were kidnapped and you're not afraid of reveling it.  
   `s0-045974` · [The Other Blue Shoe](the-other-blue-shoe/story.md) · [Prompt](the-other-blue-shoe/prompt.md) · closest in the library: `there-goes-your-name`
155. An old witch lives in a cabin deep in the woods. Problem is, her cabin violates a myriad of zoning, environmental and endangered species ordinances. You're the municipal worker sent to sort this out.  
   `s0-043634` · [The Length of a Wheelbarrow Song](the-length-of-a-wheelbarrow-song/story.md) · [Prompt](the-length-of-a-wheelbarrow-song/prompt.md) · closest in the library: `what-the-town-owed-her`
156. "Wow, what a great batch we've got this time!" exclaimed the angel looking down at all the horrified cultists. "What, did you really expect that to summon a demon? Come on, we advertised it like that because you guys need us most!"  
   `s0-008116` · [A Witness They Can’t Buy](a-witness-they-cant-buy/story.md) · [Prompt](a-witness-they-cant-buy/prompt.md) · closest in the library: `faith-and-demon`
157. You live on a frozen world, where ice magic is used to sculpt fantastic cities and carve ships from icebergs which sail the cold, grey oceans. One day you discover that you possess a different sort of magic.  
   `s0-033165` · [In a Following Sea](in-a-following-sea/story.md) · [Prompt](in-a-following-sea/prompt.md) · closest in the library: `great-winter-contest`
158. Teleportation booths have been installed in every major city across the globe and are all turning on tonight. You helped design them. Only you know the truth. We haven’t discovered teleportation yet.  
   `s0-016784` · [The Regular Way](the-regular-way/story.md) · [Prompt](the-regular-way/prompt.md) · closest in the library: `lightning-carries-one`
159. While excavating an archeological site, you've accidentally awakened an immortal queen from her deathly slumber, but instead of being evil and wanting to conquer the world, she just wants her stuff back and to move on with her life.  
   `s0-006959` · [Standing on a Spoon](standing-on-a-spoon/story.md) · [Prompt](standing-on-a-spoon/prompt.md) · closest in the library: `the-queen-they-knew`
160. you are struggling as a modern day witch because some ingredients required for casting spells are just harder and harder to acquire now.  
   `s0-040174` · [The Wire in the Biscuit Tin](the-wire-in-the-biscuit-tin/story.md) · [Prompt](the-wire-in-the-biscuit-tin/prompt.md) · closest in the library: `the-town-beneath-the-dance`
161. Your girlfriend is a superhero but you're not a villain, you're the mastermind working from the shadows making sure no one finds out about her true identity. Today she decides to tell you her super secret  
   `s0-046811` · [The Dentist’s Door](the-dentists-door/story.md) · [Prompt](the-dentists-door/prompt.md) · closest in the library: `take-your-time`
162. Unable to see herself in a mirror it falls to you to convince your self-conscious vampire daughter she looks just fine.  
   `s0-003989` · [The Angle of the Pearl Clip](the-angle-of-the-pearl-clip/story.md) · [Prompt](the-angle-of-the-pearl-clip/prompt.md) · closest in the library: `the-night-she-knew`
163. The Gods of Olympus has decided to pretend to be mortals for ten days with the only two rules being that they can't use most of their power and has to hide the fact they are gods to everyone. How do they do?  
   `s0-038350` · [The Early Shift](the-early-shift/story.md) · [Prompt](the-early-shift/prompt.md) · closest in the library: `the-one-who-gets-tired`
164. A an ancient vampire's daughter's field trip to the museum needed an extra chaperone, so he went along with it, despite having lived through most of history and thus finding it extremely boring. That was until they unveiled a... less than savory statue of him.  
   `s0-046975` · [The Grain Merchant’s Chair](the-grain-merchants-chair/story.md) · [Prompt](the-grain-merchants-chair/prompt.md) · closest in the library: `the-painted-dead`
165. As you and your adventuring party make camp for the night, you hear rustling in a nearby bush. When you take a peek, you find a band of pixies who've been following your party. They've written a lot of fanfiction about your party. One of them is wearing a tiny cosplay version of your armour  
   `s0-043493` · [A Man Carrying Soup](a-man-carrying-soup/story.md) · [Prompt](a-man-carrying-soup/prompt.md) · closest in the library: `the-spiders-hunger`
166. A demon possesses a little girl, but inside her it finds something...worse.  
   `s0-049381` · [The Other One](the-other-one/story.md) · [Prompt](the-other-one/prompt.md) · closest in the library: `the-vacant-throne`
167. A dragon kidnaps a princess. She's excited to finally be free to study swordplay like her brothers. The dragon was bored of sleeping on his hoard like other dragons and hoped fighting knights would spice up his life. When no knights come, this pair of misfits decides to go and seek adventure.  
   `s0-026028` · [Fifteen Pennies and a Brown Hen](fifteen-pennies-and-a-brown-hen/story.md) · [Prompt](fifteen-pennies-and-a-brown-hen/prompt.md) · closest in the library: `an-unreasonable-detour`
168. Your daughter loves playing pretend, claiming that she and her friends are magical warriors choosen by a pure god to fight evil. But one day, you see a live news broadcast showing footage of her and her friends in strange dresses using magic to fight a giant monster in a nearby park.  
   `s0-008701` · [The Good Crayon Tin](the-good-crayon-tin/story.md) · [Prompt](the-good-crayon-tin/prompt.md) · closest in the library: `the-queen-they-knew`
169. Your village holds a special ceremony for every child's 13th birthday. Under the midday Sun, the child's shadow would be viewed by the elders to determine what the child would grow up as. However on the day of your ceremony, you did not cast any kind of shadow.  
   `s0-006329` · [The Noon Opening](the-noon-opening/story.md) · [Prompt](the-noon-opening/prompt.md) · closest in the library: `the-place-we-keep`
170. "Sire, the hero's party is outside. It's large, too." "Fools. Not even six or seven can stand against me!" "No, sire, you misunderstand. The hero's party consists of his entire village." "Wait, what?" "They weren't happy that you razed their village. And they've all been leveling up."  
   `s0-037497` · [Three Doors Over an Oven](three-doors-over-an-oven/story.md) · [Prompt](three-doors-over-an-oven/prompt.md) · closest in the library: `the-kingdom-was-the-easy-part`
171. The kingdom you protected betrayed you. They killed your family before they took your head. There was no time save anyone you loved, but there is enough for a final curse. "Live" is the last word of the strongest mage.  
   `s0-047448` · [One Stone’s Worth](one-stones-worth/story.md) · [Prompt](one-stones-worth/prompt.md) · closest in the library: `beneath-the-golden-stars`
172. You knew the adoption agency was a little shady, but when they said "special needs" you thought "autism" or "ms" - not "ork" or "vampire." Still, you're a family now, and you'll find a way to make it work  
   `s0-003995` · [The Going Rate for a Fang](the-going-rate-for-a-fang/story.md) · [Prompt](the-going-rate-for-a-fang/prompt.md) · closest in the library: `a-place-for-the-living`
173. It's your first night on the job as a Park Ranger. Your partner gives you one last piece of advice before you start your first night shift together "If you are out in the woods and you hear a woman screaming, whatever you do, do NOT run towards the screaming."  
   `s0-013338` · [The Good Flashlight](the-good-flashlight/story.md) · [Prompt](the-good-flashlight/prompt.md) · closest in the library: `the-funny-part`
174. Everyone is born with a natural tattoo of their spirit animal. Every person gets the traits and abilities of their respective animal. But when you were born your father, having a bear tattoo and your mother, bearing a dove tattoo, were horrified. Leviathan.  
   `s0-032955` · [Somewhere I Can Stand](somewhere-i-can-stand/story.md) · [Prompt](somewhere-i-can-stand/prompt.md) · closest in the library: `a-darkness-written-under-skin`
175. Giving your True Name willingly to one of a fae is incredibly dangerous, even when you do not realize that it has happened until it is too late. An ancient Roman god, a fae warmaster, is collecting names via an unexpected technicality. "Send your names to Mars: Mars 2020"  
   `s0-035257` · [The Pink Stripe](the-pink-stripe/story.md) · [Prompt](the-pink-stripe/prompt.md) · closest in the library: `there-goes-your-name`
176. You're an enchanted suit of armor, empty on the inside. After gaining sentience you left the haunted keep you were stored in and began adventuring. As you gain notoriety as an adventurer and make friends and connections, it gets harder to keep it a secret that there's nothing behind your visor.  
   `s0-028316` · [The Other Foot](the-other-foot/story.md) · [Prompt](the-other-foot/prompt.md) · closest in the library: `the-last-thing-heaven-saw`
177. The witch that buys firstborns really just runs an orphanage, and wants to get children away from terrible people that sell their kids.  
   `s0-001332` · [Whose Ash Heap?](whose-ash-heap/story.md) · [Prompt](whose-ash-heap/prompt.md) · closest in the library: `the-bed-by-the-wall`
178. After finding out that all its servers will shut down at midnight, The Last Great King of an obscure MMORPG wanders an empty kingdom to find himself.  
   `s0-042029` · [When They Ran Out of Goose](when-they-ran-out-of-goose/story.md) · [Prompt](when-they-ran-out-of-goose/prompt.md) · closest in the library: `the-queen-they-knew`
179. Your magic is the most powerful anyone has ever seen, but where some take minutes to recharge mana, you take days  
   `s0-008767` · [A Kettle’s Worth](a-kettles-worth/story.md) · [Prompt](a-kettles-worth/prompt.md) · closest in the library: `the-villages-only-mage`
180. You're a mage that was a programmer in his previous life. You tried to revolutionize magic by making it programmable, but instead you accidently created magical "viruses". Now you're a famous traveler known to be the only one capable of fixing what people can only call "curses."  
   `s0-037863` · [Ask It Where](ask-it-where/story.md) · [Prompt](ask-it-where/prompt.md) · closest in the library: `witch-cold`
181. You last saw your wife when she left for work this morning. She just walked in the door and hugs you like she hasn't seen you for a long time. She's wearing unfamiliar clothes, her hair is longer, and you don't remember her arms having muscles. Oh, and she has a sword strapped to her back.  
   `s0-045180` · [Somebody Else’s at Breakfast](somebody-elses-at-breakfast/story.md) · [Prompt](somebody-elses-at-breakfast/prompt.md) · closest in the library: `sakura-hearted`
182. Magic has become a tool. It has labels such as good magic, or bad. It's been confined by so many rules and contracts that it's barely a shadow of what it used to be. You are going to remind the world what magic truly is.  
   `s0-005825` · [A Little Blood Under the Varnish](a-little-blood-under-the-varnish/story.md) · [Prompt](a-little-blood-under-the-varnish/prompt.md) · closest in the library: `the-villages-only-mage`
183. An ancient necromancer is forced to watch over his granddaughter while their parents are on vacation  
   `s0-044120` · [Two Lessons from the Bottom](two-lessons-from-the-bottom/story.md) · [Prompt](two-lessons-from-the-bottom/prompt.md) · closest in the library: `a-place-for-the-living`
184. A reporter somehow managed to get an interview with the most powerful villain in the city. It did not go as he imagined.  
   `s0-027880` · [Running Out of Thursdays](running-out-of-thursdays/story.md) · [Prompt](running-out-of-thursdays/prompt.md) · closest in the library: `what-the-gates-keep`
185. Everyone, including the villain, are confused as to why the male and female protagonist aren't falling in love.  
   `s0-011576` · [A Very Firm Pear](a-very-firm-pear/story.md) · [Prompt](a-very-firm-pear/prompt.md) · closest in the library: `captive-couples`
186. The 2 warring empires always ignored the merchant city state. It was convenient to have a way to keep luxuries and weapons flowing. Now that the war is over, the victorious empire wants all of that wealth. Except that all of those resources were invested in defences and technology advancement.  
   `s0-008361` · [A Copper for the Pears](a-copper-for-the-pears/story.md) · [Prompt](a-copper-for-the-pears/prompt.md) · closest in the library: `the-credit-book`
187. After being pulled through a portal into a world built on magic, you’ve become one of the most renowned adventurers. Being able to navigate any labyrinth, and solve nearly any puzzle. Helps when you’ve got a high school level understanding of modern maths and science.  
   `s0-046400` · [The Kitchen Hinge](the-kitchen-hinge/story.md) · [Prompt](the-kitchen-hinge/prompt.md) · closest in the library: `the-way-around`
188. After a brush with death at the claws of a werewolf, you manage to get back home. The following night, moonlight fills your room. You recoil in pain as you feel your body changing. Once you catch your breath, you gaze into your mirror, which is much bigger than you remember. You look adorable.  
   `s0-035712` · [One White Paw](one-white-paw/story.md) · [Prompt](one-white-paw/prompt.md) · closest in the library: `the-wolf-in-the-mirror`
189. The golem wanders down the centuries; it has forgotten its purpose.  
   `s0-012700` · [A Hat for Bess](a-hat-for-bess/story.md) · [Prompt](a-hat-for-bess/prompt.md) · closest in the library: `a-single-grain`
190. You're the all-so-feared Monster of the Grimlands. It's absurd to you, really. Every decade, the human town gives you a sacrifice, a young, virgin human bride. You just wish you could tell the town that you're running out of guest rooms for these poor ladies.  
   `s0-007860` · [The One with the Harp](the-one-with-the-harp/story.md) · [Prompt](the-one-with-the-harp/prompt.md) · closest in the library: `the-shadow-girls-promise`
191. The last wish of your sister was to cremate her and scatter the ashes in a dormant volcano. After scattering them, the ashes burst into flame! Your sister emerges from them and says, "Alright bro. This is where it gets complicated."  
   `s0-043659` · [Suspicious of Egg Salad](suspicious-of-egg-salad/story.md) · [Prompt](suspicious-of-egg-salad/prompt.md) · closest in the library: `a-curse-before-breakfast`
192. Werewolves transform under a full moon. Werebears transform under Ursa Major. Werebadgers when Mars and Earth are aligned with the sun, wereowls on a blue moon, werefoxes turn when the moon is the brightest and weredragons during a solar eclipse. On a rare night all six happen at the same time.  
   `s0-026579` · [A Patch of Ordinary Afternoon](a-patch-of-ordinary-afternoon/story.md) · [Prompt](a-patch-of-ordinary-afternoon/prompt.md) · closest in the library: `within-sandwich-distance`
193. A siren, a being who’s people are infamous for luring humans to their deaths, has genuinely fallen in love with a human who is suspicious (for obvious reasons) of their intentions. This begins a story about a kind siren and a skeptical human.  
   `s0-028800` · [The Short Chair](the-short-chair/story.md) · [Prompt](the-short-chair/prompt.md) · closest in the library: `the-unoffered-hand`
194. A week ago, your daughter asked you to prepare some real cookies and tea for a tea party today, with her and her new imaginary friend. When you bring the tray in the room, across from her sits an Eldritch Horror, sitting politely, who winks at you.  
   `s0-027364` · [Seven Shoes for Tea](seven-shoes-for-tea/story.md) · [Prompt](seven-shoes-for-tea/prompt.md) · closest in the library: `the-final-familiar`
195. There's a portal in your basement. It's always been there and the knowledge of its existence has been passed down for generations. You don't know where it leads, just that you need to throw one coin, a piece of cloth and a flower into it on every full moon.  
   `s0-018645` · [Someone to Hold the Corners](someone-to-hold-the-corners/story.md) · [Prompt](someone-to-hold-the-corners/prompt.md) · closest in the library: `the-moon-before-its-time`
196. Every samurai has an "asura" that grants their blade unique powers at a cost. Your asura allows you to triple the weight of any metal you strike. The trade off is that your blade passes through all but metallic materials. You ponder your asura's purpose, then you go west and encounter "knights"  
   `s0-007700` · [The Underside of a Shield](the-underside-of-a-shield/story.md) · [Prompt](the-underside-of-a-shield/prompt.md) · closest in the library: `blade-calls-your-name`
197. You're a Dragon who stayed with a family for hundreds of generations, now the currently youngest of them is asking you what their ancestors did back in the day  
   `s0-029065` · [The Fox Under the Hearth](the-fox-under-the-hearth/story.md) · [Prompt](the-fox-under-the-hearth/prompt.md) · closest in the library: `the-gentlest-terror`
198. There’s a city divided into 4 districts, govern by factions: knights on the north, pirates on the south, samurais on the east and cowboys on the west. And on the middle stands the only being that keeps the balance: the strongest and the wisest, the peacekeeper, and it’s you, The Bartender.  
   `s0-024987` · [The Good Ink](the-good-ink/story.md) · [Prompt](the-good-ink/prompt.md) · closest in the library: `the-greatest-conquest`
199. Pillar, a superhero, and Hate, his nemesis, stare each other down on a busy city sidewalk, both in plainclothes, battle eminent. Amongst other passers by, a man harshly pulls along a little girl by her wrist. "He's not my daddy!" she cries out. This draws both the hero and villain's attention.  
   `s0-018872` · [A Loaf of Rye Under One Arm](a-loaf-of-rye-under-one-arm/story.md) · [Prompt](a-loaf-of-rye-under-one-arm/prompt.md) · closest in the library: `the-other-half`
200. Holocene Park suffers a technical glitch, and the humans break free of their enclosure  
   `s0-039681` · [Behind the Yellow Line](behind-the-yellow-line/story.md) · [Prompt](behind-the-yellow-line/prompt.md) · closest in the library: `the-memory-under-line-zero`
201. In a world dominated by the use of magic, you were born an 'unremarkable', unable to use magic but also completely immune to its effects. Today you have discovered that society has a very unique use for people like you.  
   `s0-019238` · [Above a Sitting Magistrate](above-a-sitting-magistrate/story.md) · [Prompt](above-a-sitting-magistrate/prompt.md) · closest in the library: `the-villages-only-mage`
202. The knight grasped the blade in his hands tightly. The roar of dragons hot on his heels as he ran. "You know, when they told me to save the princess of swords from the dragon's castle. I expected an actual princess and one dragon." "Oh shut up" replied the sword.  
   `s0-035951` · [Your Other Left](your-other-left/story.md) · [Prompt](your-other-left/prompt.md) · closest in the library: `save-that-dragon`
203. You thought you were special when a goddess saved you from death and asked you to defeat the Demon King. You tried your hardest but it wasn’t enough. As you lay wounded, a mysterious group heals you. When you wake, one tells you. “The goddess lied, she enjoys our pain. Join us to defeat her”.  
   `s0-047346` · [A Boot on the Floor](a-boot-on-the-floor/story.md) · [Prompt](a-boot-on-the-floor/prompt.md) · closest in the library: `the-vacant-throne`
204. Two kings have been engaged in a bitter war for over a decade, each one performing strategic marvels from his throne. Unknown to both of them. Both of their armies have long since shaken hands and gone home as friends. The entire kingdom is in on it.  
   `s0-014319` · [The Old Lime Road](the-old-lime-road/story.md) · [Prompt](the-old-lime-road/prompt.md) · closest in the library: `strength-of-ten`
205. Two paladins are told of a princess locked up in a keep, guarded by a dragon and a platoon of guards. The two have slain their adversaries, and reached the top floor with ease. However, all of this wasn't made to protect the princess, they're protecting the world, from Her.  
   `s0-047179` · [A Penny for the Letter](a-penny-for-the-letter/story.md) · [Prompt](a-penny-for-the-letter/prompt.md) · closest in the library: `the-last-thing-heaven-saw`
206. The first faster-than-light engine test inadvertently vaporizes an entire city. Soon after, Earth receives a transmission from it's surviving inhabitants; the city is floating in deep space.  
   `s0-020746` · [The Number Four Route](the-number-four-route/story.md) · [Prompt](the-number-four-route/prompt.md) · closest in the library: `four-million-falling`
207. A sealed ancient evil breaks free and finds itself utterly unprepared for the modern world.  
   `s0-039429` · [A Little Spike at the End](a-little-spike-at-the-end/story.md) · [Prompt](a-little-spike-at-the-end/prompt.md) · closest in the library: `the-queen-they-knew`
208. Full-body cyborgs have it tough. Constant military drafts, constant body modification, constant fear of EMPs, etc. The only safe place for them is Eros-Aquarium. A place where they can shed their bodies and bathe their brains and nerves in beautiful aquariums filled with friendly fish.  
   `s0-008629` · [The Blue Handle](the-blue-handle/story.md) · [Prompt](the-blue-handle/prompt.md) · closest in the library: `the-mercy-circuit`
209. 500 Years ago, people suddenly gained magical powers based on their surname. Over the centuries, Smith went from the most common surname to the least common surname. You are the last remaining Smith, and you can create tools out of literally anything.  
   `s0-036631` · [Two Teeth Left](two-teeth-left/story.md) · [Prompt](two-teeth-left/prompt.md) · closest in the library: `the-last-thing-i-could-fix`
210. The automated factory shut down decades ago, but today it came back to life. It worked just long enough to build one last Android. The factory whispered one request of the new Android, “Please, it is essential that we be needed again. Go, bring back the humans.”  
   `s0-012921` · [A Chair at Inspection](a-chair-at-inspection/story.md) · [Prompt](a-chair-at-inspection/prompt.md) · closest in the library: `postcard-garden`
211. - 125 years ago, an ancestor of yours traded the next male in his bloodline's soul to Lucifer for untold power. A son is yet to be born, and Lucifer is sick of waiting and wants your infant daughter.  
   `s0-040214` · [First Snow in a Soup Bowl](first-snow-in-a-soup-bowl/story.md) · [Prompt](first-snow-in-a-soup-bowl/prompt.md) · closest in the library: `the-one-who-gets-tired`
212. Whenever Alice dreams, she relives the entire day of a random person on earth, sometimes strangers and sometimes people she knows in real life. Tonight, as she falls asleep, she enters the day of the man she just married.  
   `s0-009824` · [One Slice Perfectly](one-slice-perfectly/story.md) · [Prompt](one-slice-perfectly/prompt.md) · closest in the library: `self-reflection`
213. The sun exploded. Humanity fled and survived on the bottom of the frozen oceans. A new civilization on the frozen surface discovers the existence of the Old Ones. Old Ones planned for millions of years to take their planet back and their plan is set into motion.  
   `s0-047470` · [Clear to the School](clear-to-the-school/story.md) · [Prompt](clear-to-the-school/prompt.md) · closest in the library: `before-the-first-breath`
214. Our world is in constant danger of turning into a medieval-style fantasy. You are a member of a brigade tasked with maintaining old structures to see that no wizards move in, regulating riches to prevent dragons hording, clearing gnomes out of trees and the like. Describe a typical mission.  
   `s0-036024` · [The Bell Street Lending Period](the-bell-street-lending-period/story.md) · [Prompt](the-bell-street-lending-period/prompt.md) · closest in the library: `scarlet-tower`
215. Long ago, someone wished that all dragons would become housecats. Now, the magic of the wish is weakening and they are slowly starting to turn back.  
   `s0-040133` · [The Lay of the Knots](the-lay-of-the-knots/story.md) · [Prompt](the-lay-of-the-knots/prompt.md) · closest in the library: `the-gentlest-terror`
216. Tonight you get to have dinner with your girlfriends parents for the first time. Should be great... except instead of a shotgun, Her dad has superpowers...  
   `s0-038407` · [The Duck Towel](the-duck-towel/story.md) · [Prompt](the-duck-towel/prompt.md) · closest in the library: `the-night-she-knew`
217. After seeing the rise in popularity of superhero archers, Cupid decides to take to the streets as a vigilante.  
   `s0-039720` · [The Good Seats](the-good-seats/story.md) · [Prompt](the-good-seats/prompt.md) · closest in the library: `take-your-time`
218. You've recently left a cult, something the members were suspiciously okay with. After a few days, the sky turns blood red. You recognize it; the old gods are returning.  
   `s0-013783` · [The Good Suitcase](the-good-suitcase/story.md) · [Prompt](the-good-suitcase/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
219. Your significant other has always been a dork for fantasy. They happen to love dragons in particular. That's why you can't wait to see their face when they learn they married a dragon tonight.  
   `s0-027814` · [Three and a Half](three-and-a-half/story.md) · [Prompt](three-and-a-half/prompt.md) · closest in the library: `the-gentlest-terror`
220. You carry a legendary blade famous for the trait that it can only be swung at an evil foe, Being a well known hero you are tasked with killing the infamous “Black knight” however upon confronting the armored outlaw you find your blade won’t move against the armored figure.  
   `s0-037231` · [One Crown Each](one-crown-each/story.md) · [Prompt](one-crown-each/prompt.md) · closest in the library: `blade-calls-your-name`
221. Years ago, you and your twin sibling flipped a coin to decide who would rule the kingdom and who would leave. However, you cheated and used a two-headed coin – not to win the throne, but to win your freedom. Years later, your sibling finds out what you did and is furious.  
   `s0-037533` · [Good Oak](good-oak/story.md) · [Prompt](good-oak/prompt.md) · closest in the library: `a-throne-neither-wanted`
222. You, a low level minion, was accidentally transported to a secret endgame dungeon. The monsters there think you’re cute and begin to train you before sending you home.  
   `s0-038244` · [Violets on the Rim](violets-on-the-rim/story.md) · [Prompt](violets-on-the-rim/prompt.md) · closest in the library: `the-last-monster`
223. After being exorcised from an 8 year old girl, a demon is then possessed by the same girl, now 16, who dedicated her life to researching demon possession and extracting revenge.  
   `s0-025592` · [Teeth First](teeth-first/story.md) · [Prompt](teeth-first/prompt.md) · closest in the library: `a-perfectly-normal-hobby`
224. The war between the Werewolves and the Vampires have been going on for decades now, with all the conflict happening far from civilization. One day, there is a new variable to the war, one that has appeared from nowhere. A Wendigo.  
   `s0-028995` · [The Thursday Run](the-thursday-run/story.md) · [Prompt](the-thursday-run/prompt.md) · closest in the library: `within-sandwich-distance`
225. The Deep Woods are a fearsome place, filled with screams and lights and terrible magic. But in the depths of the forest lives an ancient dragon who constructs all the sounds and sights to keep people away, because he just wants to be left alone.  
   `s0-031232` · [The Nine O’Clock Scream](the-nine-oclock-scream/story.md) · [Prompt](the-nine-oclock-scream/prompt.md) · closest in the library: `the-gentlest-terror`
226. You wear magic dampening bands normally reserved for keeping criminals from casting spells. Why? Because your spells are ludicrously more powerful than average, and the bands limit you enough to not break everything.  
   `s0-005210` · [Green Stitching](green-stitching/story.md) · [Prompt](green-stitching/prompt.md) · closest in the library: `a-note-of-spite`
227. A woman wakes up and realises she has the ability to talk to and understand her cats, after initial excitement she realises her cats are sociopathic bullying monsters.  
   `s0-020080` · [The Gentle Voice](the-gentle-voice/story.md) · [Prompt](the-gentle-voice/prompt.md) · closest in the library: `the-cat-who-had-enough`
228. A blind women suspects her husband is invisible.  
   `s0-007617` · [Something Ahead of Her](something-ahead-of-her/story.md) · [Prompt](something-ahead-of-her/prompt.md) · closest in the library: `the-last-thing-heaven-saw`
229. A woman is cursed to kill every man she falls in love with. She falls in love with a man cursed with immortality  
   `s0-051546` · [Seventeen Minutes Past Eight](seventeen-minutes-past-eight/story.md) · [Prompt](seventeen-minutes-past-eight/prompt.md) · closest in the library: `captive-couples`
230. Those gifted with magic draw their power from the elements. Not traditional elements, but elements from the Periodic Table.  
   `s0-037013` · [A Little One After](a-little-one-after/story.md) · [Prompt](a-little-one-after/prompt.md) · closest in the library: `fourth-house`
231. You did it, you've invented a time machine! As you're about to take its first trip a tired lady who looks like she hasn't seen sun in years flashes infront of you and says "Can you please provide Name, date of birth, reson for your trip and also of course start and end date of your journey."  
   `s0-047149` · [The Good Umbrellas](the-good-umbrellas/story.md) · [Prompt](the-good-umbrellas/prompt.md) · closest in the library: `the-trouble-with-tuesdays`
232. the kingdom's armies fell victim as the wizards failed to comprehend what the Dark Lord's magic was, for it was beyond the supernatural..it was gunpowder, it was radar, and it was technologies that should not have yet been created  
   `s0-017872` · [The Dancing on Thursdays](the-dancing-on-thursdays/story.md) · [Prompt](the-dancing-on-thursdays/prompt.md) · closest in the library: `beneath-the-golden-stars`
233. An orphan, you were the constant target of assassins seeking your family's fortune. A maid and butler always protected you. At 18, you learn that they are the assassins who killed your parents and protect you out of guilt.  
   `s0-018949` · [The Button Works](the-button-works/story.md) · [Prompt](the-button-works/prompt.md) · closest in the library: `twelve-in-the-room`
234. Years ago a curse was cast that all people wearing costumes would turn into real versions of the costumes. This is now an annual, known and accepted phenomenon.  
   `s0-048913` · [Five Minutes Fast](five-minutes-fast/story.md) · [Prompt](five-minutes-fast/prompt.md) · closest in the library: `the-wrong-side-of-the-part`
235. As a child, you spent many summers at a relative’s cabin, playing with a girl in the woods. You realized she was imaginary years later. You return to the cabin as an adult, finding her shoes where neither you or your relative could’ve put them. Things get stranger as you continue.  
   `s0-018515` · [The Hole in the Left Toe](the-hole-in-the-left-toe/story.md) · [Prompt](the-hole-in-the-left-toe/prompt.md) · closest in the library: `the-bed-by-the-wall`
236. Superhero origin, but the powers completely contradict the personality. For example, a blacksmith's son has affinity to water, a fisherman's daughter is a pyromancer, a priest is a necromancer.. so on and so forth  
   `s0-033287` · [The Lobster’s Mark](the-lobsters-mark/story.md) · [Prompt](the-lobsters-mark/prompt.md) · closest in the library: `the-second-door`
237. After Medusa was defeated you was put in charge of taking all the statues away. You went alone first, to acess the situation. But instead of the lair of a monster, you found a small cabin surrounded by a big garden with statues. And in front of each, a small wooden box with a handwritten letter  
   `s0-047867` · [A Pebble on Each Box](a-pebble-on-each-box/story.md) · [Prompt](a-pebble-on-each-box/prompt.md) · closest in the library: `the-morning-her-hand-moved`
238. In this town, amongst the heroes, villains, monsters, angels, and everything in between, there is only one place considered truly neutral, where all factions can meet and relieve tensions. It’s a tiny little bar, under a bridge, owned and operated by a singular sweet old man.  
   `s0-006897` · [Under the West End](under-the-west-end/story.md) · [Prompt](under-the-west-end/prompt.md) · closest in the library: `stay-out-of-my-city`
239. The barbarian raiding party thought this would be a nice, simple village for them to pillage. But nobody told them that Old Man Jefferson used to be a dragon-slaying, kingdom-felling and overall really damn strong Archmage.  
   `s0-013975` · [Four Pennies, Then](four-pennies-then/story.md) · [Prompt](four-pennies-then/prompt.md) · closest in the library: `the-greatest-conquest`
240. It was something Ancient and Powerful, from before the time of the Foreign New Gods. They labeled it a Demon because they didn’t understand, and attempted to drive it away. But it returned, it returned because it heard the calls of children fleeing a bloody battle.  
   `s0-028043` · [One Boot Off](one-boot-off/story.md) · [Prompt](one-boot-off/prompt.md) · closest in the library: `a-knock-in-someone-elses-sleep`
241. Super-speed can power a city without polluting. Super-healing can provide an endless supply of donor blood. Weather manipulation ends droughts. Your job is to convince superheroes to use their powers for practical purposes instead of fighting crime, and you’re very good at it.  
   `s0-037273` · [One Bare Foot on the Concrete](one-bare-foot-on-the-concrete/story.md) · [Prompt](one-bare-foot-on-the-concrete/prompt.md) · closest in the library: `stay-out-of-my-city`
242. Your party is made up of you, the Warrior; Jillian, the Thief; Azgorazdak, the Wizard; and Fitz, the Bard. However, you are the only one who passed the Perception check: Fitz is actually 3 kobolds in a trenchcoat and fake beard.  
   `s0-018279` · [The Coat Fund](the-coat-fund/story.md) · [Prompt](the-coat-fund/prompt.md) · closest in the library: `the-late-familiar`
243. A sidekick is forced to infiltrate a party the villains are hosting, only to find out that they're much nicer and more respectful of her than the heroes ever were.  
   `s0-016016` · [The Good Napkins](the-good-napkins/story.md) · [Prompt](the-good-napkins/prompt.md) · closest in the library: `exchange-program`
244. "You know if those two weren't supervillains they'd be the perfect example of a happily married couple. I'm sometimes jealous by how supportive and understanding they are to each other."  
   `s0-026195` · [One Mug Still on It](one-mug-still-on-it/story.md) · [Prompt](one-mug-still-on-it/prompt.md) · closest in the library: `a-crown-in-the-bargain`
245. For a thousand years you've been trapped inside of a magical sword. Warriors from every century have wielded you in glory. Now you only grace the battlefields of public parks and camping grounds as a novelty sword some L.A.R.P. enthusiast bought on craigslist.  
   `s0-041867` · [The Baron’s Bus Fare](the-barons-bus-fare/story.md) · [Prompt](the-barons-bus-fare/prompt.md) · closest in the library: `the-place-laid-for-her`
246. "Another 'hero'? *sigh* For the thousandth time, I am a DARK goddess, NOT an evil one."  
   `s0-018665` · [A Door in Every Shadow](a-door-in-every-shadow/story.md) · [Prompt](a-door-in-every-shadow/prompt.md) · closest in the library: `anatomy-of-a-god`
247. 2000 years from now, history is misunderstood and retold as a series of myths where nations are represented as individual gods,citizens as worshipers and corporations and NGOs as demons/angels(lesser gods).Chronicle current world crises in the style of ancient myths.  
   `s0-020720` · [Her Good Tin](her-good-tin/story.md) · [Prompt](her-good-tin/prompt.md) · closest in the library: `the-morning-her-hand-moved`
248. Recently you have bought your first home. Turns out it is MUCH larger on the inside than it is on the outside. You've been searching for the exit for three years. You discover new rooms everyday with magical lands and danger. Everyone knows your the Master but not all wish you well.  
   `s0-034111` · [Six Paces from the Front Door](six-paces-from-the-front-door/story.md) · [Prompt](six-paces-from-the-front-door/prompt.md) · closest in the library: `fourth-house`
249. Medieval Fantasy Setting. The farther you go away from the towns and citys the bigger the monsters become. No one knows if there is an End to the world.  
   `s0-030535` · [The Other Side of the Latch](the-other-side-of-the-latch/story.md) · [Prompt](the-other-side-of-the-latch/prompt.md) · closest in the library: `the-night-harvest`
250. You're among the most powerful mages in the world. But you're self-taught: while your reserves of mana are great, your versatility is... lacking. You decide to finally try attending a school for spellcraft to see what you can learn.  
   `s0-016721` · [Half an Egg](half-an-egg/story.md) · [Prompt](half-an-egg/prompt.md) · closest in the library: `spells-from-every-block`
251. In your world, magic comes from elemental pearls that are found within the ocean. More powerful pearls are found deeper, but the depths are also home to more dangerous predators. You are a pearl diver, a necessary profession where many die young but those that survive find fortune quickly.  
   `s0-007857` · [Second-Best Boots](second-best-boots/story.md) · [Prompt](second-best-boots/prompt.md) · closest in the library: `what-the-ocean-keeps`
252. You study magic at the top school in the world. Your village saved every penny to send you, but you suck. You find the spells hard to pronounce and memorize. They always feel odd, till one day you discover something called a "dictionary" and you see everyone is pronouncing them incorrectly.  
   `s0-026770` · [A Fire That Behaves Itself](a-fire-that-behaves-itself/story.md) · [Prompt](a-fire-that-behaves-itself/prompt.md) · closest in the library: `spells-from-every-block`
253. Merfolk have finally emerged from the ocean, ready for diplomatic relations. As they finish listing off their current demands and needs, someone asks why “no pollution” wasn’t mentioned.  
   `s0-016635` · [Filed Under Marine Choir](filed-under-marine-choir/story.md) · [Prompt](filed-under-marine-choir/prompt.md) · closest in the library: `one-cargo-at-a-time`
254. You are Oelia. A deity of such immense power you can control Zeus and Hades with a simple whisper. You have been forgotten as you chose a simple life. Songs of you have been quiet for thousands of years, until one day you hear a child singing a song from a book you thought was burned long ago.  
   `s0-005506` · [One Finished Boot](one-finished-boot/story.md) · [Prompt](one-finished-boot/prompt.md) · closest in the library: `the-one-who-gets-tired`
255. As a Lich you've spent your eternity in the shadows ensuring the small nation you own is a safe haven for the races that wish a peaceful life, however you get news that a local orc settlement was destroyed by a group of adventurers proclaiming that they will 'save the nation.'  
   `s0-016654` · [The Good Scissors](the-good-scissors/story.md) · [Prompt](the-good-scissors/prompt.md) · closest in the library: `the-greatest-conquest`
256. After cheating on a woman who was secretly a witch, a man is cursed with a size-shifting manhood which becomes inversely-proportional to the love he has for each woman he makes love to.  
   `s0-029651` · [The Cricket Whites](the-cricket-whites/story.md) · [Prompt](the-cricket-whites/prompt.md) · closest in the library: `swan-and-sword`
257. The commonly used placeholder text "lorem ipsum" is actually a secret incantation. After centuries it has been repeated enough times for its magic to manifest  
   `s0-040547` · [If You Lose the Photograph](if-you-lose-the-photograph/story.md) · [Prompt](if-you-lose-the-photograph/prompt.md) · closest in the library: `the-ink-that-walked`
258. So tell me this, elf. If you're so much better than humans at everything, then how come even though your ancient civilization dates back millenia before we "crawled out of the mud pits", you're still riding around on horses and swinging sharp pieces of metal just like us?  
   `s0-009010` · [Warm Dust](warm-dust/story.md) · [Prompt](warm-dust/prompt.md) · closest in the library: `elven-in-laws`
259. The fay realised its mistake the moment it 'stole' the human's name, for it had inherited all of the crippling burdens that came with it. "No refunds, buyer beware," the human simply said.  
   `s0-047396` · [A Beetle in the Frost](a-beetle-in-the-frost/story.md) · [Prompt](a-beetle-in-the-frost/prompt.md) · closest in the library: `there-goes-your-name`
260. The Gods of ancient mythologies are real and they gain power based on how often their names are spoken. Explain what effect this has on the Egyptian god Isis  
   `s0-040074` · [The Tin Crown on the Washing Line](the-tin-crown-on-the-washing-line/story.md) · [Prompt](the-tin-crown-on-the-washing-line/prompt.md) · closest in the library: `the-morning-her-hand-moved`
261. Durning a televised birthday celebration, the world’s oldest person turns 125, at the moment of turning, her wrinkles split open—revealing scales, and wings burst from her shoulders. There’s a burst of flame, and the TV feed goes dead. Humans are embryonic dragons, and the elderly are hatching.  
   `s0-025831` · [The Third Turn](the-third-turn/story.md) · [Prompt](the-third-turn/prompt.md) · closest in the library: `the-place-we-keep`
262. You are a reclusive loner with a passion for cooking and a fancy for exotic herbs and spices. The villagers, however, seem to think that you're a witch.  
   `s0-022825` · [Two Chairs](two-chairs/story.md) · [Prompt](two-chairs/prompt.md) · closest in the library: `the-town-beneath-the-dance`
263. You are the God of small things and you were quite content with your lot-until the purge.Your temples lay burnt, your priests bathed in their own blood your priestesses shared the same fate yet only after being violated.They will pay for you are the god of small things- small not insignificant  
   `s0-008500` · [The Penny in the Lining](the-penny-in-the-lining/story.md) · [Prompt](the-penny-in-the-lining/prompt.md) · closest in the library: `the-one-who-gets-tired`
264. Your sister is getting married but she’s pressured you to find a date. Not knowing anyone that could help, caused by having severe social anxiety, you summon a demon. Or try to at least, using all the right instructions, you summon Lucifer instead. Turns out he also needs a date to a wedding.  
   `s0-016219` · [The Chair Beside Mine](the-chair-beside-mine/story.md) · [Prompt](the-chair-beside-mine/prompt.md) · closest in the library: `the-ring-between-lives`
265. A superhero has a split personality, with neither his hero half nor his civilian half knowing that they are the same person. The rest of the city has figured it out, however, and is doing their best to keep his secret from himself.  
   `s0-041871` · [The Hand on the Seat](the-hand-on-the-seat/story.md) · [Prompt](the-hand-on-the-seat/prompt.md) · closest in the library: `take-your-time`
266. You're the hero of the most cliche fantasy story ever, there's goblins, magic, a princess and a villainous mage, after you finally reach the end of the antagonist lair, the princess runs at him , begging for him to protect her.  
   `s0-031112` · [A Penny, Then](a-penny-then/story.md) · [Prompt](a-penny-then/prompt.md) · closest in the library: `an-unreasonable-detour`
267. You picked up an injured cat and patched it up overnight. The next morning, you woke up to see a family of witches standing beside your bed, and one of them is holding the injured cat in her arms. That witch said, “My cat wants to adopt you. So you’re now one of us.”  
   `s0-006340` · [Six Hooks in the Hall](six-hooks-in-the-hall/story.md) · [Prompt](six-hooks-in-the-hall/prompt.md) · closest in the library: `the-cat-who-had-enough`
268. You are the mayor of a city surrounded by seemingly terrifying monsters. The dragon helps with the smithing, the vampires help with the overnight work, the lich runs the local apothecary. Everyone does their part and the city works. It's always problematic when heroes come to visit.  
   `s0-027493` · [The Nursery Bill](the-nursery-bill/story.md) · [Prompt](the-nursery-bill/prompt.md) · closest in the library: `stay-out-of-my-city`
269. There is a well in your village that never dries up, never freezes over and always has the clearest water that heals many ailments. One cold winter day, when you accidentally slip on ice and fall in, you find out why.  
   `s0-043959` · [The First Cup](the-first-cup/story.md) · [Prompt](the-first-cup/prompt.md) · closest in the library: `a-little-winter-for-sale`
270. As a gargoyle, life was simple, just ward the manor from evil. But without an heir, the Master of the house cast a spell to bring you to life and named you their sole inheritor. Apart from some hauntings, life's been peaceful for 200yrs, that is until you began receiving letters from the HOA...  
   `s0-018290` · [Interesting Weather](interesting-weather/story.md) · [Prompt](interesting-weather/prompt.md) · closest in the library: `golden-lion`
271. "I saw it during WW1. It had no meat, no bones, just veins and nerves. And there it was, striding toward us, bullets sliding off it like water. Men came apart or became things just being nearby. We know now it's a war god from another world. And it was drawn by our war like a fly to a wound. "  
   `s0-025433` · [All His Bits](all-his-bits/story.md) · [Prompt](all-his-bits/prompt.md) · closest in the library: `never-a-mascot`
272. Every soul has a color, the prisms revealed that to us. From the red souls and their mastery of fire, to the blue souls who can live beneath the waves. When you stepped before the prism there was no color, just an empty void. This was all you saw before the prism cracked and shattered.  
   `s0-027562` · [The Bubble in the Glass](the-bubble-in-the-glass/story.md) · [Prompt](the-bubble-in-the-glass/prompt.md) · closest in the library: `spirit-heart`
273. You are a princess whose parents have just informed you that they have arranged a marriage for you, and the wedding is next month. Which is rather inconvenient, as you were planning to launch a coup d'etat and seize your father's throne that day.  
   `s0-018521` · [Six Minutes for the Flowers](six-minutes-for-the-flowers/story.md) · [Prompt](six-minutes-for-the-flowers/prompt.md) · closest in the library: `a-crown-in-the-bargain`
274. As the heroes of the city lay on the ground, the villain leans in and whispers “It’s funny how Dad always thought I was the weakest.”  
   `s0-026933` · [A Separate Contract](a-separate-contract/story.md) · [Prompt](a-separate-contract/prompt.md) · closest in the library: `the-funny-part`
275. "She's not the hero we deserve, or need, or even want actually. We've asked her to stop doing it a couple of times, but she just sort of keeps showing up", said the Commissioner to the new Mayor.  
   `s0-028555` · [Little Steps](little-steps/story.md) · [Prompt](little-steps/prompt.md) · closest in the library: `empire-within`
276. When your medical nanobot was sabotaged, the 'accident' left you immortal. The occult immortals of your city have reached out socially.  
   `s0-002249` · [Two Places at Supper](two-places-at-supper/story.md) · [Prompt](two-places-at-supper/prompt.md) · closest in the library: `a-busy-year-for-dying`
277. You were once the most celebrated knight in your kingdom. You managed to slay the wizard who terrorized your town...but at the cost of your human form. You've inhabited an animal's body for the past ten years.  
   `s0-039554` · [The Blue Shirt](the-blue-shirt/story.md) · [Prompt](the-blue-shirt/prompt.md) · closest in the library: `the-devourers-table`
278. Suddenly all over the world, the sky was completely covered by a gray blanket of clouds. After a month, suddenly the clouds disappear with a voice saying "Sorry for the wait. The rework of Sky has now been enabled. Enjoy!" and the sky is now filled with floating islands and cities.  
   `s0-052704` · [The Last Runway Light](the-last-runway-light/story.md) · [Prompt](the-last-runway-light/prompt.md) · closest in the library: `new-eden-moon`
279. You love fighting this villian. Because even thought he has immense powers he's quite fun to actually battle, quite chill when you thwart his plans, and a bit incompetent when it comes to villiany. The problem is that now his mother is here.  
   `s0-013586` · [Yours in Hope](yours-in-hope/story.md) · [Prompt](yours-in-hope/prompt.md) · closest in the library: `mother-of-monsters`
280. Japan is known for vending machines, which can be found everywhere selling anything from coffee to used unmentionables. Stumbling back to your hotel you discover old one in an alley selling attributes: Strength, Charisma, Brutality, Time, etc. and you have just enough change to purchase three.  
   `s0-035099` · [Two Sugars in Room Six](two-sugars-in-room-six/story.md) · [Prompt](two-sugars-in-room-six/prompt.md) · closest in the library: `the-weight-of-everyone`
281. The color of someone's hair determines their magic. Then, someone invents hair dye.  
   `s0-025864` · [The Flat of My Hand](the-flat-of-my-hand/story.md) · [Prompt](the-flat-of-my-hand/prompt.md) · closest in the library: `the-wrong-side-of-the-part`
282. For 200 years after The Collapse humanity has been trying to rebuild itself. As a young child you were always told never to cross the mountains but have always been curious. When a stranger passes through town saying they need to cross you decide to tag along and see what's there.  
   `s0-012926` · [The Green Pane](the-green-pane/story.md) · [Prompt](the-green-pane/prompt.md) · closest in the library: `caelorum`
283. After saving the world the hero has a ton of legendary artefacts lying around which were no longer needed for the lifestyle of a retiree. That is not to say they went to waste however, for example a legendary blade that could cut through anything makes short work of firewood after all  
   `s0-047017` · [The Drawer with the Good Spoons](the-drawer-with-the-good-spoons/story.md) · [Prompt](the-drawer-with-the-good-spoons/prompt.md) · closest in the library: `a-reasonable-declaration`
284. At age 21, you and your SO cast a strange love spell to swap bodies one day a week. 8 years later, your fiancee is really sick of you body swapping with your ex, but you don't know how to undo the spell.  
   `s0-016604` · [The Good Bag](the-good-bag/story.md) · [Prompt](the-good-bag/prompt.md) · closest in the library: `a-place-for-the-living`
285. A legendary sword has ended up being melted as scrap designated go be used in a railgun.  
   `s0-033448` · [Assorted Iron](assorted-iron/story.md) · [Prompt](assorted-iron/prompt.md) · closest in the library: `the-last-thing-i-could-fix`
286. "Gotta move move with the times." Cupid said, Barret .50 BMG over his shoulder and wearing his heart decal'd black tactical vest. "I can make people fall in love at ranges of over 2200 meters now."  
   `s0-023639` · [The Short Sleeve](the-short-sleeve/story.md) · [Prompt](the-short-sleeve/prompt.md) · closest in the library: `a-crown-in-the-bargain`
287. After years of remaining silent, a Gargoyle decides to have a frank discussion with the vigilante who broods atop them.  
   `s0-015796` · [Shoe Paper](shoe-paper/story.md) · [Prompt](shoe-paper/prompt.md) · closest in the library: `the-other-half`
288. A pantheon of gods are discussing their paladins, clerics and the feats attributed to them. Every mundane thing has its own god. You, a minor god of dust, have only a ragged old hermit as your "paladin". You wonder what feats to give him to gain the approval of the other gods.  
   `s0-015445` · [The Good Elbow](the-good-elbow/story.md) · [Prompt](the-good-elbow/prompt.md) · closest in the library: `the-one-who-gets-tired`
289. The eldritch entity tears its way through the building, shredding metal and paper with equal ease, just before it could tear you apart however it stops and looks directly at you with every one of its innumerable eyes. It recognises you.  
   `s0-025767` · [Eleven Seconds on the Footbridge](eleven-seconds-on-the-footbridge/story.md) · [Prompt](eleven-seconds-on-the-footbridge/prompt.md) · closest in the library: `the-bait-remembers`
290. You are a teenager in an extremely remote jungle tribe. Westerners visit your home for the first time and are eager to participate in your culture. You and your friend devise increasingly absurd "traditions" in order to test the limits of the visitors' open-mindedness.  
   `s0-001405` · [At the First Bend](at-the-first-bend/story.md) · [Prompt](at-the-first-bend/prompt.md) · closest in the library: `festival-of-lights`
291. Since birth, you have been raised to become a circus performer and you became exceptionally good at it. But the crowds give you the jitters, so with few marketable skills besides your athletic abilities, you applied to become a demon hunter.  
   `s0-027563` · [The Catcher’s Swing](the-catchers-swing/story.md) · [Prompt](the-catchers-swing/prompt.md) · closest in the library: `still-taking-runaways`
292. An AI and golem meet and fall in love, two creations of humanity that found their other half. Now they are making a creation of their own, a child of magic, science, and true love.  
   `s0-028937` · [The Returns Room](the-returns-room/story.md) · [Prompt](the-returns-room/prompt.md) · closest in the library: `self-reflection`
293. Medieval times, a woman is accused by villagers of being a witch and she is put in a cage to drown, after 3 minutes she is not dead so they burn her at the stake but she survives that too, villagers now realize they finally found a real witch and don’t know what to do next...  
   `s0-044077` · [A Single Green Stick](a-single-green-stick/story.md) · [Prompt](a-single-green-stick/prompt.md) · closest in the library: `beneath-the-golden-stars`
294. The Sand Witch has won the baking competition for the past twenty four years in a row, but this year will be different, this year you have one of the few copies of the Nom’nom’nomicon.  
   `s0-032644` · [A Good Pencil Cross](a-good-pencil-cross/story.md) · [Prompt](a-good-pencil-cross/prompt.md) · closest in the library: `the-final-familiar`
295. It's 2076, and you've just found a prehistoric outlawed vehicle in your late grandfather's garage- a manually driven, fossil fuel powered car.  
   `s0-039996` · [The Good Mugs](the-good-mugs/story.md) · [Prompt](the-good-mugs/prompt.md) · closest in the library: `the-engine-under-the-sand`
296. In a world where magic is forbidden, you are responsible for processing new inmates who are magic users. Little does anyone know, you have magical abilities yourself.  
   `s0-038336` · [The Property Window](the-property-window/story.md) · [Prompt](the-property-window/prompt.md) · closest in the library: `the-administrators`
297. A phenomena begins to occur where newborn babies are found amidst the aftermath of natural disasters. Tsunamis, avalanches, wild fires, destructive lightning storms, etc. These 'Storm-Born' humans grow up with powers based on the disasters that birthed them.  
   `s0-016123` · [The Lines Len Knew](the-lines-len-knew/story.md) · [Prompt](the-lines-len-knew/prompt.md) · closest in the library: `the-other-hand`
298. You finally convince your parents to send you to magic camp. However, when you arrive you discover it's not a camp where you learn sleight of hand, it's a camp for people who are actually magic, and you have no abilities whatsoever.  
   `s0-004617` · [Which Hand?](which-hand/story.md) · [Prompt](which-hand/prompt.md) · closest in the library: `the-villages-only-mage`
299. On a world that doesn't spin two kingdoms of humanity exist on opposite sides of the planet, in a twilight between an impassable frozen tundra and scorching desert of death. Twin Moons orbit in opposing directions, casting shadows moving just slow enough to permit travel and trade between both.  
   `s0-027811` · [The White Mile](the-white-mile/story.md) · [Prompt](the-white-mile/prompt.md) · closest in the library: `the-shadow-that-nested`
300. After months at sea, your barrelman finally spots land. As your galleon sails closer to land, you are awestruck. There is a city with high rise structures, carriages that hover above the ground, and a fleet of ships made out of unknown material approaches your ship.  
   `s0-038024` · [First Sight Money](first-sight-money/story.md) · [Prompt](first-sight-money/prompt.md) · closest in the library: `one-cargo-at-a-time`
301. You and your sister have a unique ability. When you concentrate on a person you can see the worse thing they will do over the course of their entire life. Your sister, she sees the best thing they will do.  
   `s0-036433` · [Forty-One Seconds](forty-one-seconds/story.md) · [Prompt](forty-one-seconds/prompt.md) · closest in the library: `the-sister-behind-her-smile`
302. Three legendary heroes fought against Hydra, the first one, shot arrows against it, the second one, used a very ancient and powerful magic to paralyse the monster and then the third one cut off his head. As Hydra grew two more heads, one of the heroes said, "this could be extremely profitable"  
   `s0-007312` · [The Crown Inside the O](the-crown-inside-the-o/story.md) · [Prompt](the-crown-inside-the-o/prompt.md) · closest in the library: `what-the-gates-keep`
303. "Ma'am you can't bring your emotional support dragon inside the restaurant."  
   `s0-007938` · [Which One Said Dumplings](which-one-said-dumplings/story.md) · [Prompt](which-one-said-dumplings/prompt.md) · closest in the library: `save-that-dragon`
304. The courageous hero foretold to defeat the dark queen instead falls in love and marries her, settles down and has a kid, you. Years later, you're awkward parents send you off to university, and the "new" dark lord attacks the city and kidnaps you without realizing who your parents are.  
   `s0-018874` · [A Little Silver Fish](a-little-silver-fish/story.md) · [Prompt](a-little-silver-fish/prompt.md) · closest in the library: `what-the-gates-keep`
305. What was supposed to be 24 weeks will now be 24 years, the colonists inbound to the star base you maintain have missed their slingshot around saturn. Now, the sole custodian, must care for an empty city until their arrival, alone.  
   `s0-004165` · [Eight Hundred Metres from the Bakery](eight-hundred-metres-from-the-bakery/story.md) · [Prompt](eight-hundred-metres-from-the-bakery/prompt.md) · closest in the library: `the-star-that-followed-the-bells`
306. A centuries old witch is confused at the number of teenagers coming to her hut and yelling obscenities at the opposite gender before thanking her after she cursed them to be the opposite gender. She decides to ask one of them for an explanation.  
   `s0-036619` · [The Good Mirror](the-good-mirror/story.md) · [Prompt](the-good-mirror/prompt.md) · closest in the library: `what-the-town-owed-her`
307. You are a completely normal guy with a superhero girlfriend. You know it's a dangerous line of work so you go out of your way to avoid it. You never run into danger to help. You never get involved with investigations. You both just treat it like your girlfriend's day job. Tonight is date night.  
   `s0-008234` · [The Table by the Kitchen Door](the-table-by-the-kitchen-door/story.md) · [Prompt](the-table-by-the-kitchen-door/prompt.md) · closest in the library: `exchange-program`
308. "For the *last time*, just because I dress like an edgelord and live in a giant castle constructed out of obsidian within a region of high volcanic activity DOES NOT mean I'm a villain! That's just, like, my aesthetic, bro!"  
   `s0-046541` · [The Ringing Bowl](the-ringing-bowl/story.md) · [Prompt](the-ringing-bowl/prompt.md) · closest in the library: `the-funny-part`
309. Centuries ago a race of alien mystics happened upon Earth and on encountering humanity chose to bind our nascent magical abilities out of fear of what we might one day become. Now they have returned to discover denying us magic made us become something far stronger than they ever imagined.  
   `s0-033928` · [The Duck on Page Two](the-duck-on-page-two/story.md) · [Prompt](the-duck-on-page-two/prompt.md) · closest in the library: `the-other-hand`
310. The programmers of the world wake up to find that they can do magic by writing (and with focused speaking) programs. What are C, C++, Java, Python, Haskell and other major languages like? Which are 'regular magic', 'beginner's magic' and 'dark arts' etc.? What is your day like?  
   `s0-039545` · [The Undersides of the Seats](the-undersides-of-the-seats/story.md) · [Prompt](the-undersides-of-the-seats/prompt.md) · closest in the library: `spells-from-every-block`
311. As someone who enjoys betting, you've seen a lot of horses with weird names. But even by those standards, 'Z'othrh'thoxr, Destroyer Of Worlds' is a very unusual one.  
   `s0-047620` · [Call Your Mother](call-your-mother/story.md) · [Prompt](call-your-mother/prompt.md) · closest in the library: `the-weight-of-here`
312. A little girl was recently given a possessed doll. Luckily for her, her big brothers action figures are able to thwart it at every turn.  
   `s0-034159` · [Captain Crash Takes the Stairs](captain-crash-takes-the-stairs/story.md) · [Prompt](captain-crash-takes-the-stairs/prompt.md) · closest in the library: `still-taking-runaways`
313. You're a magic practitioner specialising in Ice magic, and after testing a new freeze spell awaken in your home to find a thick layer of dust on everything and no idea how much time has passed.  
   `s0-026397` · [The Neighbor’s Sandglass](the-neighbors-sandglass/story.md) · [Prompt](the-neighbors-sandglass/prompt.md) · closest in the library: `the-first-kingdom-was-late-on-taxes`
314. You are a jaded family law attorney. You've seen it all--or so you thought. Today you're meeting with a visibly pregnant woman about a new case. "Custody battle?” you ask. She nods. "Against the father?” "No," she says, in a terse voice. "Against the fae. The one he promised his firstborn to."  
   `s0-017998` · [The Big Key with the Wax on It](the-big-key-with-the-wax-on-it/story.md) · [Prompt](the-big-key-with-the-wax-on-it/prompt.md) · closest in the library: `the-bat-at-the-door`
315. As events unfold around it that could be world-ending, an AI looks at one of its earliest memories; back when it was a humble roomba decades ago, it got tucked in by a little girl that had misunderstood her fathers words of "the roomba is tired". The AI contemplates, did it do right by her?  
   `s0-017113` · [Leave His Light Showing](leave-his-light-showing/story.md) · [Prompt](leave-his-light-showing/prompt.md) · closest in the library: `the-cat-who-had-enough`
316. I remember my mom asking me to draw what heaven looked like, as I believed it was where my sister lived. "What you drew is called a forest" said an officer visiting me that afternoon, "and now we need you to tell us where."  
   `s0-008011` · [The Handprint in the Picnic Table](the-handprint-in-the-picnic-table/story.md) · [Prompt](the-handprint-in-the-picnic-table/prompt.md) · closest in the library: `where-the-paint-runs-out`
317. Your elder brother is the demon king, your younger sister is the ArcAngel of light, your auntie is a army general of earth, your uncle is a demi-God, your mom is the queen of death and your father is the god of life. But you are a normal human who got adopted by the most dysfunctional family.  
   `s0-015885` · [Two Fingers All the Way Home](two-fingers-all-the-way-home/story.md) · [Prompt](two-fingers-all-the-way-home/prompt.md) · closest in the library: `the-one-who-gets-tired`
318. when you promised your eternal service to the ancient lich for their arcane secrets, you never expected you’d have to be their tech support.  
   `s0-047280` · [It Was Already Tonight](it-was-already-tonight/story.md) · [Prompt](it-was-already-tonight/prompt.md) · closest in the library: `the-administrators`
319. At 18 years of age, everyone gets a weapon based on their personality and strengths. All your friends got traditional weaponry, but you...oh, you got something interesting that no one knows how to wield.  
   `s0-040735` · [A Cherrywood Handle](a-cherrywood-handle/story.md) · [Prompt](a-cherrywood-handle/prompt.md) · closest in the library: `feast-of-the-noble-blades`
320. Casinos are secretly aware that people with mild telepathic and telekinetic abilities exist and operate special security teams to detect and handle the problem quietly. One of these teams encounters something they have never seen before.  
   `s0-029633` · [No Spin](no-spin/story.md) · [Prompt](no-spin/prompt.md) · closest in the library: `the-bait-remembers`
321. A PTSD support group for children who've returned from adventures in magical lands.  
   `s0-031120` · [Seven Minutes Past](seven-minutes-past/story.md) · [Prompt](seven-minutes-past/prompt.md) · closest in the library: `the-help-network`
322. Your party is beginning to suspect that the stoic and competent paladin that joined you last week, who never removes their armor, is in fact five hamsters in a magical suit of armor.  
   `s0-035749` · [The Third Hand](the-third-hand/story.md) · [Prompt](the-third-hand/prompt.md) · closest in the library: `the-first-broken-oath`
323. Due to a minor typo, the city starts building homeless smelters.  
   `s0-011713` · [The Key After Ten](the-key-after-ten/story.md) · [Prompt](the-key-after-ten/prompt.md) · closest in the library: `four-million-falling`
324. Your village is built around an old tree that is worshipped as a god and protector. You’ve always been skeptical about the nature of tree and its supposed abilities, but one day you notice a wizard from out of town ‘speaking’ with the tree, seemingly deep in conversation.  
   `s0-005711` · [Forty-Three Knees](forty-three-knees/story.md) · [Prompt](forty-three-knees/prompt.md) · closest in the library: `the-house-beneath-the-horns`
325. *ALERT* Dimensions 4, 13, 90, and 52½ require extreme maintenance. Until it is done the residents of each dimension will be housed with their Dimension 1 counterparts, thank you for your cooperation.  
   `s0-016819` · [Where the Post Went In](where-the-post-went-in/story.md) · [Prompt](where-the-post-went-in/prompt.md) · closest in the library: `the-color-that-comes-home`
326. The witch in the woods exchanged so many wishes for First Borns. Years later some kings and queens start kidnapping their kids back. You and your siblings gang up to rescue your brothers and sisters from the irresponsible people who gave up their children for wises in the first place.  
   `s0-047145` · [A Knock at Knee Height](a-knock-at-knee-height/story.md) · [Prompt](a-knock-at-knee-height/prompt.md) · closest in the library: `the-wolves-kept-watch`
327. Years ago, you promised your first-born child to a fairy. These days, you're happily living with your fairy wife and half-fae child.  
   `s0-008441` · [The Goose Cushion](the-goose-cushion/story.md) · [Prompt](the-goose-cushion/prompt.md) · closest in the library: `the-bed-by-the-wall`
328. The Legendary Hero and his "A" team of adventurers (a knight, a wizard and a ninja) have been captured by the Dark Lord and now it's up to his "B" team (a bard, a thief and jester) all lead by the Hero's mom to rescue them and defeat the lord of darkness once and for all.  
   `s0-043120` · [Back with the Horses](back-with-the-horses/story.md) · [Prompt](back-with-the-horses/prompt.md) · closest in the library: `what-the-gates-keep`
329. In a world of creatures with wonderous abilities like elves and dwarves, humans seem a bit... lacklustre in comparison. It seems that the gods agree the newer races are too OP, and thus hold a conference to discuss balance changes for the world, with you as humanity's representative.  
   `s0-006579` · [Three Possible Versions of Lunch](three-possible-versions-of-lunch/story.md) · [Prompt](three-possible-versions-of-lunch/prompt.md) · closest in the library: `the-one-who-gets-tired`
330. after an apocalypse you are the last human alive. traveling the country side in your increasing age you slowly stumble into more and more things before realizing that magic is returning to the world. today you spot a village of elves, the first intelligent things you have seen in over 30 years.  
   `s0-016500` · [A Hitch in the Bell](a-hitch-in-the-bell/story.md) · [Prompt](a-hitch-in-the-bell/prompt.md) · closest in the library: `the-first-kingdom-was-late-on-taxes`
331. You want so badly to be a Hero. But your powers are, frankly, terrifying. Heroes struggle to trust you, and all the older Villains keep trying to mentor you.  
   `s0-038414` · [Imagine Another Pickle](imagine-another-pickle/story.md) · [Prompt](imagine-another-pickle/prompt.md) · closest in the library: `undisclosed`
332. A wyvern, after hibernating for the past 3000 years, rises again to have a feast. The location of its burrow? Detroit Michigan.  
   `s0-038142` · [The Bigger S](the-bigger-s/story.md) · [Prompt](the-bigger-s/prompt.md) · closest in the library: `a-little-winter-for-sale`
333. Your a technical support agent for magic wands and spells.  
   `s0-026810` · [A Clean Mug by the Sink](a-clean-mug-by-the-sink/story.md) · [Prompt](a-clean-mug-by-the-sink/prompt.md) · closest in the library: `magical-girl-pr`
334. You are a Mage in an adventuring party but life is made difficult by an author that can't spell. Your party consists of you, a Brad, a Worrier and a Saucerer.  
   `s0-014707` · [Violets Round the Edge](violets-round-the-edge/story.md) · [Prompt](violets-round-the-edge/prompt.md) · closest in the library: `spells-from-every-block`
335. A little blind girl find a stray dog, and decides to adopt it. The Big Bad Wolf goes along with it because he thinks she’s cute.  
   `s0-007614` · [A Small, Foolish Jingle](a-small-foolish-jingle/story.md) · [Prompt](a-small-foolish-jingle/prompt.md) · closest in the library: `ultimate-evil-dog`
336. As an angsty teen, you used to try out various spells, with none of them working. Now, you're much older, and realize some of the spells you casted are beginning to work...  
   `s0-032380` · [Three Dollars on Fridays](three-dollars-on-fridays/story.md) · [Prompt](three-dollars-on-fridays/prompt.md) · closest in the library: `until-im-big`
337. Upon entering the Magic School every student is chosen by a Grimoire. You were chosen by an dirty and ancient looking Grimoire. The title of the Book is the Necronomicon.  
   `s0-008603` · [Custody of the Knees](custody-of-the-knees/story.md) · [Prompt](custody-of-the-knees/prompt.md) · closest in the library: `a-perfectly-normal-hobby`
338. You've finally secured a dragon for your dungeon! But now you have a village's worth of people outside your tower with torches and pitchforks, angry that you stole their town mascot and one child's pet.  
   `s0-045509` · [The Third Hole](the-third-hole/story.md) · [Prompt](the-third-hole/prompt.md) · closest in the library: `the-gentlest-terror`
339. In an instant, everyone on Earth develops the ability to shapeshift, but it takes a while for everyone to find out that staying as a form for too long locks you in that form forever. You're a caseworker specializing in helping people who got stuck in a form come to terms with the changes  
   `s0-007595` · [The Crooked Strip on the Sill](the-crooked-strip-on-the-sill/story.md) · [Prompt](the-crooked-strip-on-the-sill/prompt.md) · closest in the library: `transitions-in-common`
340. You are the wielder of the sword of light. And the sword of darkness. And the sword of twilight. And a sword of that moment at the dawn of a july morning where the rising sun coats everything in just a slight shimmer of vermilion . And the swo....  
   `s0-038033` · [One Line per Sword](one-line-per-sword/story.md) · [Prompt](one-line-per-sword/prompt.md) · closest in the library: `blade-calls-your-name`
341. A mage sent to the snowy woods to banish a terrifyingly powerful ice elemental that has killed dozens of people discovers that they're not really malevolent or dangerous at all. They're just really lonely and don't understand why the humans they kidnap and try to befriend keep freezing to death  
   `s0-047567` · [The Short Thumb](the-short-thumb/story.md) · [Prompt](the-short-thumb/prompt.md) · closest in the library: `the-bride-who-came-back`
342. You attend the Magic School for the Gifted. Hooray... That is until you realize everyone there is a Mary Sue Chosen One with their own prophecy to fulfill. And you... aren't.  
   `s0-027784` · [A Question Mark over Whale](a-question-mark-over-whale/story.md) · [Prompt](a-question-mark-over-whale/prompt.md) · closest in the library: `an-ordinary-education`
343. As a magical creature, the popularity of "welcome mats," made entering homes a breeze. But now, so many new ones have different messages making it hard to figure out if you can go in or not. Like can you "live, laugh, love (Inside?)" What do you do with "Glad you're here?"  
   `s0-019712` · [The Dry Corner](the-dry-corner/story.md) · [Prompt](the-dry-corner/prompt.md) · closest in the library: `the-door-knows-home`
344. “Humans are so weak, the best weapons they have are tiny, dull claws!” “That’s why they build weapons.” “They do what now?”  
   `s0-008495` · [The Good Spoon](the-good-spoon/story.md) · [Prompt](the-good-spoon/prompt.md) · closest in the library: `the-place-laid-for-her`
345. Programmers explain their code to rubber ducks for debugging, witches and wizards keep familiars around for the same purpose - to talk to about their problems until they figure out their spells and incantations.  
   `s0-038504` · [The Good Trousers](the-good-trousers/story.md) · [Prompt](the-good-trousers/prompt.md) · closest in the library: `the-late-familiar`
346. Create your own version of a utopia, a perfect city, then burn it to the ground in a way you see fit.  
   `s0-023731` · [The Bells at the Empty Stops](the-bells-at-the-empty-stops/story.md) · [Prompt](the-bells-at-the-empty-stops/prompt.md) · closest in the library: `stay-out-of-my-city`
347. After stumbling near the forge you reach out to brace your fall by placing your hands on the burning coals. Surprisingly however you feel no pain, you look down to see your hands are glowing bright red like heated metal. As you remove your hands from the flames they quickly return to normal.  
   `s0-037023` · [The Open String](the-open-string/story.md) · [Prompt](the-open-string/prompt.md) · closest in the library: `the-first-cold`
348. Describe a Nerf-War in the most dramatic, war story type way  
   `s0-006683` · [The Last Battle for 19 Wren Street](the-last-battle-for-19-wren-street/story.md) · [Prompt](the-last-battle-for-19-wren-street/prompt.md) · closest in the library: `the-first-wound`
349. You're supposed to hate each other, yet every encounter draws you both closer. She's a skilled assassin, just like you, and you're both tasked to take each other out...your feelings get in the way of that though...  
   `s0-009184` · [How’s the Ankle?](hows-the-ankle/story.md) · [Prompt](hows-the-ankle/prompt.md) · closest in the library: `late-for-dinner`
350. The Hero bursts into the room. "DEMON KING! WHERE IS THE PRINCESS?!" The Demon King looks up from a game he was playing with his servant and says, "Huh? ....She left like, a year ago. Did.....did it take you a whole year to get here?"  
   `s0-018885` · [The Goose at the Mill](the-goose-at-the-mill/story.md) · [Prompt](the-goose-at-the-mill/prompt.md) · closest in the library: `the-vacant-throne`
351. The local museum is run by an eccentric old man who knows the opening pieces like he was there for their whole history. His secret? He’s a secret dragon who figured out if you display your hoard, people will give you new things to display.  
   `s0-037459` · [Until She Has a Door Again](until-she-has-a-door-again/story.md) · [Prompt](until-she-has-a-door-again/prompt.md) · closest in the library: `the-hoarders-house`
352. The three rules have been passed down from generation to generation: One, when it visits, do not refuse it entry. Two, when it offers a gift, do not reject its generosity. Three, when it leaves, do not turn your back until it is no longer in sight. In this way, our family has been kept safe.  
   `s0-047137` · [One Brown Sleeve](one-brown-sleeve/story.md) · [Prompt](one-brown-sleeve/prompt.md) · closest in the library: `the-inheritance-remembers`
353. The Elder Gods have awoken from their slumber, but instead of causing havoc and destroying the world, they become more focused on winning bingo, talking about the good old days, and complaining about all those young kids on their phones.  
   `s0-034957` · [The Groove in the Table](the-groove-in-the-table/story.md) · [Prompt](the-groove-in-the-table/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
354. A writer, trapped in his own book, regrets not writing more intresting female characters  
   `s0-030387` · [Three Drawers Sliding Shut](three-drawers-sliding-shut/story.md) · [Prompt](three-drawers-sliding-shut/prompt.md) · closest in the library: `the-names-on-the-cups`
355. The hero didn’t snap when the villain killed her family. She didn’t snap when the king forced her into exile and turned her friends against her. But the person in the line in front of her at the tavern has been deciding what to order for fifteen minutes now and all hell is about to break loose.  
   `s0-018877` · [The Quarter-Hour Cough](the-quarter-hour-cough/story.md) · [Prompt](the-quarter-hour-cough/prompt.md) · closest in the library: `the-greatest-conquest`
356. Fire tickled the back of the Dragonling's throat, yet flame would not come. Mother was hunting, and there were invaders in the nest. He needed to protect his siblings.  
   `s0-036035` · [The Old Skin](the-old-skin/story.md) · [Prompt](the-old-skin/prompt.md) · closest in the library: `the-gentlest-terror`
357. A new girl moves in next door. Every night she sings her heart out. She has a wonderful voice. Suddenly one night she doesn’t sing. You try to hear what’s going on through the walls and all you hear is sobbing. You talk to her through the thin walls  
   `s0-025692` · [A Whole Verse for One Flight](a-whole-verse-for-one-flight/story.md) · [Prompt](a-whole-verse-for-one-flight/prompt.md) · closest in the library: `no-one-like-me`
358. The "Shh" sound that parents make to children at night is actually an ancient spell that keeps a terrible nocturnal evil at bay  
   `s0-048701` · [The Biscuit Tin](the-biscuit-tin/story.md) · [Prompt](the-biscuit-tin/prompt.md) · closest in the library: `the-inheritance-remembers`
359. A necromancer falls in love with the hero of the land and does their best to win them over, but the macabre nature of their magic causes every attempt to end in horrific failure. Tell the story of the Nec-Romancer.  
   `s0-035509` · [A Heart Around the Hyphen](a-heart-around-the-hyphen/story.md) · [Prompt](a-heart-around-the-hyphen/prompt.md) · closest in the library: `a-place-for-the-living`
360. On their 13th birthday everyone is assigned a guardian beast, to protect and even lay down their lives. You get a butterfly. Sensing your dismay, it says "I may be small and frail, but the flaps of my wings have been known to cause hurricanes."  
   `s0-050840` · [The Length of Our Orchard](the-length-of-our-orchard/story.md) · [Prompt](the-length-of-our-orchard/prompt.md) · closest in the library: `pine-hollow-warning`
361. The gunpowder age pushed most mages into support and healing positions. You are the last of your kind, a battle wizard  
   `s0-041916` · [Two Halves of a Bell](two-halves-of-a-bell/story.md) · [Prompt](two-halves-of-a-bell/prompt.md) · closest in the library: `the-villages-only-mage`
362. You are a shapeshifter and a young girl takes you home as her pet dog, you’ve been with her for years when she brings her new boyfriend home. He reeks of death and bad intentions. You try to warn her but she doesn’t listen, that is until he tries to harm her in front of you  
   `s0-009100` · [How Serious a Shoe Could Be](how-serious-a-shoe-could-be/story.md) · [Prompt](how-serious-a-shoe-could-be/prompt.md) · closest in the library: `transitions-in-common`
363. In your world, friendship is literally magic. However, your bond must be true. Magic is bluer the more friends you have, and it's also stronger. Your cousin is the second strongest sorcerer alive. The strongest? You, with red magic and an absolute hatred for everyone you've ever met.  
   `s0-007489` · [The Other Flour Tin](the-other-flour-tin/story.md) · [Prompt](the-other-flour-tin/prompt.md) · closest in the library: `the-shape-of-mercy`
364. You stumble upon evidence of supernatural powers in your family's bloodline. It only takes a simple ritual to access the abilities. Unfortunately for you, this is also how you find out you were adopted.  
   `s0-043881` · [Under D for Dead](under-d-for-dead/story.md) · [Prompt](under-d-for-dead/prompt.md) · closest in the library: `the-one-who-gets-tired`
365. When everyone turns 18, they receive a pet which is figurative of their personality. You're the first person to receive a dragon...  
   `s0-020384` · [The Peppermint Pocket](the-peppermint-pocket/story.md) · [Prompt](the-peppermint-pocket/prompt.md) · closest in the library: `a-beginner-of-considerable-age`
366. A dragon kidnaps a Princess and threatens to devour her if the kingdom doesn’t give up its treasure. To the Dragon’s surprise, The kingdom cheers for the princess’s death.  
   `s0-037588` · [Unless There’s a Tag on It](unless-theres-a-tag-on-it/story.md) · [Prompt](unless-theres-a-tag-on-it/prompt.md) · closest in the library: `the-gentlest-terror`
367. In the last 300 years, the line between human and machine has grown so blurry as to be effectively indistinguishable. This proves a nasty shock for the elves and other fantasy creatures that used to make a hobby of tormenting us.  
   `s0-013287` · [The Cutlery Drawer](the-cutlery-drawer/story.md) · [Prompt](the-cutlery-drawer/prompt.md) · closest in the library: `the-five-minute-warranty`
368. A sixteen-year-old boy who has lived his entire life in a monastery inhabited solely by men sneaks out and sees a girl.  
   `s0-009420` · [The Onion in My Hood](the-onion-in-my-hood/story.md) · [Prompt](the-onion-in-my-hood/prompt.md) · closest in the library: `silver-gown`
369. Amendment #4517: Due to Dave's actions, a new rule has been added once again- The introduction of nanotechnology to create a 'magic system' on a primitive world is prohibited. Edit: You may not use bio-engineering either Dave. Edit 2: Or any other advanced technology.  
   `s0-018889` · [The Cradle Blanket](the-cradle-blanket/story.md) · [Prompt](the-cradle-blanket/prompt.md) · closest in the library: `right-of-way`
370. The minotaur gives you a simple offer, adventurer; instead of killing you, he/she will escort you out of the labyrinth safely, IF... you agree to go on a date afterwards!  
   `s0-041464` · [A Place for Orro](a-place-for-orro/story.md) · [Prompt](a-place-for-orro/prompt.md) · closest in the library: `coiled-together`
371. "A child not embraced by the village will burn it down to feel its warmth."  
   `s0-052504` · [The Sound Parts of Three Blankets](the-sound-parts-of-three-blankets/story.md) · [Prompt](the-sound-parts-of-three-blankets/prompt.md) · closest in the library: `the-bride-who-came-back`
372. 1 The village seer had a prophecy on your pregnant mother: "Your womb carries the most powerful man to ever live, but one loved by misfortune." The seer was right except for one thing, there wasn't 1, but 2. Your powerful twin brother, and you, a powerless man w/ the worst luck in the world.  
   `s0-042856` · [While It’s Low](while-its-low/story.md) · [Prompt](while-its-low/prompt.md) · closest in the library: `a-throne-neither-wanted`
373. As a child, you were always thought of as "the weird twin" by everyone who wasn't family. One day, you learn that your twin was not born a twin; you are a changeling, left by fairies who stole your human sibling. Your parents just decided to raise you as well after they rescued your "twin."  
   `s0-038013` · [The Seventh Stair](the-seventh-stair/story.md) · [Prompt](the-seventh-stair/prompt.md) · closest in the library: `the-bed-by-the-wall`
374. A stereotypical High School Anime, but the main character is a loud and proud American girl from Texas who moved to Japan with her family.  
   `s0-046831` · [Two Empty Squares](two-empty-squares/story.md) · [Prompt](two-empty-squares/prompt.md) · closest in the library: `a-little-more-room`
375. The legends of Fey stealing human babies is true. However, they only take them from abusive homes, raising the child in safety whilst the Changeling wreaks havoc. You are a changeling left to an abusive family.  
   `s0-042482` · [The Spoon Put Out a Leaf](the-spoon-put-out-a-leaf/story.md) · [Prompt](the-spoon-put-out-a-leaf/prompt.md) · closest in the library: `the-bed-by-the-wall`
376. You're wandering a museum, delighting in the array of ancient painting sand artifacts. A painting catches your eye. You stop and stare at it until something clicks. There's no doubt about it, the subject of this painting is you. Not you as you are now, but a past life. You remember everything.  
   `s0-016185` · [Before Breakfast](before-breakfast/story.md) · [Prompt](before-breakfast/prompt.md) · closest in the library: `where-the-paint-runs-out`
377. Familiars are a reflection of the soul. You have always been seen as arrogant, stoic, and even abrasive. Everyone expected your familiar to be a dragon or elemental. But after the summoning you realize you can no longer hide your true feelings as this is the cutest creature you have ever seen.  
   `s0-047052` · [The Folded Ear](the-folded-ear/story.md) · [Prompt](the-folded-ear/prompt.md) · closest in the library: `the-bass-part`
378. : It's been three years since society has collapsed. Most people who made it through the blast have been claimed by things that came after. You're doing fine. Going from homeless to a hunter-gatherer was much less of a dramatic change than you'd think. The meek have inherited the Earth.  
   `s0-031431` · [The Bad Wheel](the-bad-wheel/story.md) · [Prompt](the-bad-wheel/prompt.md) · closest in the library: `the-room-that-waited`
379. A small tavern with good food is owned by the retired God of Balance. Waitress is a super-android 50,000 years from the future. Janitor is the best super soldier and general. Chef is the first and strongest mage. Bodyguard is the Grim Reaper who was fired. None of them know each other's identity  
   `s0-037628` · [Five Forks](five-forks/story.md) · [Prompt](five-forks/prompt.md) · closest in the library: `an-r-with-four-legs`
380. Your old adventuring party left you in the old dwarves mines to die. You were rescued by your now-wife and her clan. After some years, you find a retired member of your old party in the tavern.  
   `s0-047214` · [The Caller’s Bell](the-callers-bell/story.md) · [Prompt](the-callers-bell/prompt.md) · closest in the library: `the-kingdom-was-the-easy-part`
381. You've had enough: Your peers on the high court never saw you as an equal, your job continues to demand more and reward less, and even the sovereign, once a friend, now views you more as an asset than an ally. You, the kingdom's last mage, will no longer stand this treatment. It's time to go.  
   `s0-018436` · [The Crooked Handle](the-crooked-handle/story.md) · [Prompt](the-crooked-handle/prompt.md) · closest in the library: `beneath-the-golden-stars`
382. When the king dies, a 100 floor tower falls from the sky and the crown returns to the top floor. Many climbers form adventuring parties to reach the top in hope of being the next ruler.  
   `s0-052614` · [Half a Pie in the Turnip Field](half-a-pie-in-the-turnip-field/story.md) · [Prompt](half-a-pie-in-the-turnip-field/prompt.md) · closest in the library: `let-it-burn`
383. You find an abandoned puppy hiding from the rain on your doorstep. This “puppy” is actually the child of Cerberus, the puppy was cast out due to it being born with the deformity of only having one head.  
   `s0-045756` · [The Boot Under the Radiator](the-boot-under-the-radiator/story.md) · [Prompt](the-boot-under-the-radiator/prompt.md) · closest in the library: `the-weight-of-here`
384. Your phone is sentient, and knows the girl you like is interested in you. It uses auto-correct to try and "subtlety" get you to ask her out. This has been going on for a while.  
   `s0-021277` · [Until Four](until-four/story.md) · [Prompt](until-four/prompt.md) · closest in the library: `before-she-gets-tired`
385. "If a dwarf wields a hammer, dodge it. In an elf uses magic, counter it. If a human uses a sniper rifle, run or else you're screwed."  
   `s0-023940` · [A Boiled Egg for Toll](a-boiled-egg-for-toll/story.md) · [Prompt](a-boiled-egg-for-toll/prompt.md) · closest in the library: `the-ninety-year-barrier`
386. Your hobby is keeping an eye out for people who look like they might be important, whispering in their ear that you know their "secret", and escaping dramatically. Unknown to you, entire secret societies tremble in fear of the "Whisperer".  
   `s0-044235` · [The Fare to the Hospital](the-fare-to-the-hospital/story.md) · [Prompt](the-fare-to-the-hospital/prompt.md) · closest in the library: `angels-at-fashion-week`
387. "For the last time, at day I'm a centaur, at night I'm a vampire, at the full moon I'm a werewolf, when I'm in water I'm a merman, during the hottest day I'm a dragon and at the coldest night I'm a yeti."  
   `s0-009199` · [Fish Uncle](fish-uncle/story.md) · [Prompt](fish-uncle/prompt.md) · closest in the library: `an-ordinary-education`
388. After years of being hunted, a group of dragons decide to go undercover as humans using their magic. When 20 years come and go, they all regroup and discuss their experiences with each other.  
   `s0-008598` · [The Whole Washing Line](the-whole-washing-line/story.md) · [Prompt](the-whole-washing-line/prompt.md) · closest in the library: `the-gentlest-terror`
389. You are a shapeshifter. You can change your form to look like anyone. But you don't remember who you were originally.  
   `s0-008263` · [Visibly Cold](visibly-cold/story.md) · [Prompt](visibly-cold/prompt.md) · closest in the library: `the-wrong-side-of-the-part`
390. You’re suddenly transported to another world where magic is cast by perfectly pronouncing an ancient language. This language happens to be your native tongue  
   `s0-019739` · [Which End, Paul?](which-end-paul/story.md) · [Prompt](which-end-paul/prompt.md) · closest in the library: `what-the-wind-wanted`
391. "The light can never go out," explained the old lighthouse operator. "Ships don't need us. Haven't in quite some time. It's the people here on land who'll suffer if that light ever goes out."  
   `s0-031890` · [The Crooked Tile](the-crooked-tile/story.md) · [Prompt](the-crooked-tile/prompt.md) · closest in the library: `four-million-falling`
392. As a child, every adventurer is assigned a class for their life. You've been assigned to be a White Mage. Dreading a life in the background saving a bunch of idiots that get all the glory, you aim to carve your own path. Tell the tale of the Harmacist.  
   `s0-052308` · [Knock Gently](knock-gently/story.md) · [Prompt](knock-gently/prompt.md) · closest in the library: `the-shape-of-mercy`
393. The Duke has decided to make you, the youngest servant in their household, into their heir. As such you are forced into noble society as the 2nd most powerful heir in the kingdom. Much to the surprise of the other nobles who now either vie for your support or demise.  
   `s0-008958` · [Names and Shoe Sizes](names-and-shoe-sizes/story.md) · [Prompt](names-and-shoe-sizes/prompt.md) · closest in the library: `strength-of-ten`
394. Every year, a man is sent into the caves as a sacrifice to the gods. When you are sent in, you discover a Utopian society run by gods where the “sacrifices” are playing games and living life to its fullest.  
   `s0-003639` · [The Blue Breadcloth](the-blue-breadcloth/story.md) · [Prompt](the-blue-breadcloth/prompt.md) · closest in the library: `the-morning-her-hand-moved`
395. A woman becomes possessed by a demon who, at first, terrorizes her and everyone around her. But after some time, the demon learns of her tragic life and it makes him so, so sad. Without being able to communicate with humans, the demon does his best to help his victim turn her life around.  
   `s0-031130` · [Half a Sleeve](half-a-sleeve/story.md) · [Prompt](half-a-sleeve/prompt.md) · closest in the library: `the-painted-dead`
396. The dragon has been laying waste to the countryside. In an effort to appease the beast, the princess is sacrificed on a hill outside the castle. The dragon approaches the princess and says, "There has got to be an easier way to get you out for poker night.  
   `s0-026589` · [Thursday at the Mill](thursday-at-the-mill/story.md) · [Prompt](thursday-at-the-mill/prompt.md) · closest in the library: `save-that-dragon`
397. About three years ago, your sister fell off the roof and stopped in mid-air. She was the first known victim of the Pause. As of today, almost 97 percent of the world’s population is Paused.  
   `s0-026849` · [The Kitchen Chair](the-kitchen-chair/story.md) · [Prompt](the-kitchen-chair/prompt.md) · closest in the library: `the-other-hand`
398. A necromancer tries to find the perfect gift for his daughter.  
   `s0-000944` · [Two Inches to Spare](two-inches-to-spare/story.md) · [Prompt](two-inches-to-spare/prompt.md) · closest in the library: `a-place-for-the-living`
399. [TT] You wake up, make yourself a nice cup of coffee and enjoy the view of the morning sun rising from the sea. Then you remember that your house isn't supposed to be anywhere near a sea...  
   `s0-020858` · [Three Good Swallows](three-good-swallows/story.md) · [Prompt](three-good-swallows/prompt.md) · closest in the library: `woods-at-night`
400. A bard managed to seduce a dragon and they had an adorable child. Now, as the child has grown up and is entering college, you pay a wisit to your ex to discuss paying tuition fees.  
   `s0-019778` · [A Pocket I Can Sit On](a-pocket-i-can-sit-on/story.md) · [Prompt](a-pocket-i-can-sit-on/prompt.md) · closest in the library: `clerics-infernal-ex`
401. Humans have gained the ability to use the calories stored in their bodies to expel blasts of energy. Two new casts of people emerge. The overweight are now living bombs that rule society. Anyone who wants to be thin just has to shoot off a little energy.  
   `s0-016765` · [The Spare Pin](the-spare-pin/story.md) · [Prompt](the-spare-pin/prompt.md) · closest in the library: `the-weight-they-never-counted`
402. A half-starved vampire wakes up in a coffin in the middle of the desert. After breaking out they find a clock with a note saying it’s counting down to sunrise. They see a town in the far distance and begin running to it hoping to make there before sunrise.  
   `s0-028590` · [The Skinny Shape on the Road](the-skinny-shape-on-the-road/story.md) · [Prompt](the-skinny-shape-on-the-road/prompt.md) · closest in the library: `what-the-sun-is-owed`
403. In a world where magic exists, but is overly complicated and yields little results, wizards struggle to secure funding for their experiments.  
   `s0-042297` · [Crowns per Syllable](crowns-per-syllable/story.md) · [Prompt](crowns-per-syllable/prompt.md) · closest in the library: `the-administrators`
404. A woman falls in love with a recurring character in her dreams and throws away her (awake) life so that she can always be with him.  
   `s0-040971` · [Twenty Minutes After the Teeth](twenty-minutes-after-the-teeth/story.md) · [Prompt](twenty-minutes-after-the-teeth/prompt.md) · closest in the library: `self-reflection`
405. You, the family dog, have acquired minor telekinesis and have been using it to inconspicuously help your family. When the family cat acquires similar powers and the two of you establish a telepathic connection, you have to protect your family from the cat's mischief.  
   `s0-010338` · [The Little Brass Bell](the-little-brass-bell/story.md) · [Prompt](the-little-brass-bell/prompt.md) · closest in the library: `the-cat-who-had-enough`
406. Most immortals grow detached and bored with time. But you instead found a nice hobby - mentoring heroes. It lets you use your centuries of experience, keeps you sharp, you get to see the results of your work for many years after - and it is often an opportunity to fake your death.  
   `s0-018736` · [A Second Candle](a-second-candle/story.md) · [Prompt](a-second-candle/prompt.md) · closest in the library: `young-immortals`
407. The pagan gods watch with amusement as humanity still remember them by naming their mightiest vessels after them, long after they stopped worshiping them. When war against aliens break out, the old gods subtly aid the humans, not wanting the last homage to them to be taken lightly.  
   `s0-044038` · [Two Ovens](two-ovens/story.md) · [Prompt](two-ovens/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
408. As the ice began to recede around the edges of Antarctica, small ancient buildings had been revealed.  
   `s0-003829` · [Room for One Boot](room-for-one-boot/story.md) · [Prompt](room-for-one-boot/prompt.md) · closest in the library: `before-the-first-breath`
409. You are a very powerful superhero living in a small, quiet town. Very few people know of you, much less how powerful you are, but you are exposed when a notorious supervillain picks your town as an out of the way hideout. You have it all under control, but the big city heroes are very annoying.  
   `s0-047621` · [Flag the Load](flag-the-load/story.md) · [Prompt](flag-the-load/prompt.md) · closest in the library: `stay-out-of-my-city`
410. "Your honor, the evidence is clear and undeniable. While my client may have been a 'mad genius' who sought to 'dominate the city' with his 'army of evil', I present that he did actually not break any laws or statutes in his actions. The defense rests."  
   `s0-045037` · [Fourth on the Sheet](fourth-on-the-sheet/story.md) · [Prompt](fourth-on-the-sheet/prompt.md) · closest in the library: `empire-within`
411. In a world where medicine is forbidden as "interfering with fate", a serial HEALER is on the loose.  
   `s0-001902` · [A Good Coffin](a-good-coffin/story.md) · [Prompt](a-good-coffin/prompt.md) · closest in the library: `the-thousandth-fall`
412. A little invisible girl spends her days scaring everyone she meets, who all think she's a ghost. Scared and alone, she finds comfort in a little blind boy.  
   `s0-004988` · [The Better Half](the-better-half/story.md) · [Prompt](the-better-half/prompt.md) · closest in the library: `a-perfectly-normal-hobby`
413. The children danced and sang "rain rain go away", unaware of the shaman observing them who spent hours summoning the rain.  
   `s0-017833` · [Seven Toes on the Left Boot](seven-toes-on-the-left-boot/story.md) · [Prompt](seven-toes-on-the-left-boot/prompt.md) · closest in the library: `what-the-wind-wanted`
414. You are a retired supervillain who decided to become the gadget provider for many minor heroes. You've made everything possible to remain low to the point of no one knowing you even exist; however, your skills are required again — this time to help a bullied heroine not to fall into evil.  
   `s0-006467` · [Dear Parts](dear-parts/story.md) · [Prompt](dear-parts/prompt.md) · closest in the library: `undisclosed`
415. You rule the land with a wand whose power overwhelms all others. Some call it the barrage of fire, others the metallic whirlwind. Some simply refer to it as death itself. But only you know the wand’s true name, inscribed in the handle: AK-47.  
   `s0-018028` · [Through Lunch](through-lunch/story.md) · [Prompt](through-lunch/prompt.md) · closest in the library: `last-stormweaver`
416. Parents can now give their new born children 10 hours of their own memories, however they don't unlock until they turn 18. You're an unassuming kid with an unassuming life on your18th birthday you wake up with some unbelievable memories. You go down stairs to find you parents waiting.  
   `s0-050100` · [Only Since This Morning](only-since-this-morning/story.md) · [Prompt](only-since-this-morning/prompt.md) · closest in the library: `only-eighteen`
417. In a world where everyone is born with a different superpower, you were born with nothing. Until, on your 18th birthday, you discover your power. You can steal over peoples powers.  
   `s0-023943` · [A Very Small Sock](a-very-small-sock/story.md) · [Prompt](a-very-small-sock/prompt.md) · closest in the library: `late-onset`
418. An elder god is summoned by a six year-old girl who just wants a friend.  
   `s0-040623` · [A Place for the Guest](a-place-for-the-guest/story.md) · [Prompt](a-place-for-the-guest/prompt.md) · closest in the library: `the-final-familiar`
419. Your magical talent is a literal pathetic fallacy—your emotional state influences the weather. Your only regret is letting people know, because the steps they are willing to take to change your mood when they don’t like the weather is becoming extreme.  
   `s0-028883` · [Goat, Miscellaneous](goat-miscellaneous/story.md) · [Prompt](goat-miscellaneous/prompt.md) · closest in the library: `laughing-clouds`
420. You have the power to lucid dream and fully control your experience. Every night is an amazing experience. One night you stumble upon a strange girl in your dream, that you have no control over. "I'm being chased," she says. "This was the only place where they wouldn't find me."  
   `s0-042568` · [The Moon in the Passenger Seat](the-moon-in-the-passenger-seat/story.md) · [Prompt](the-moon-in-the-passenger-seat/prompt.md) · closest in the library: `the-shadow-girls-promise`
421. "Halt foul demon! I know of your true name and so you must obey my every command!" "Wha- Why would you knowing my name make me obey you all of a suden? What are you gonna do? Call my parents or something? I swear humans myths about demon control are the weirdest.."  
   `s0-028763` · [The Dent in the Yellow Chair](the-dent-in-the-yellow-chair/story.md) · [Prompt](the-dent-in-the-yellow-chair/prompt.md) · closest in the library: `clerics-infernal-ex`
422. You fall in a love with the woman of your dreams. You've always noticed the tattoo she has on her hand of an old man, claiming it's her father, whose passed away. After growing old with her, the older you get, the more you seem to recognize that old man. It's you, at the age of 70.  
   `s0-044454` · [A Cancelled Order](a-cancelled-order/story.md) · [Prompt](a-cancelled-order/prompt.md) · closest in the library: `the-ink-that-walked`
423. In this universe all tattoos are magical but difficult to ink, powerful mages have 3 or sometimes 4. Fireballs and lightning are common choices. You’ve been transported here from Earth, with a full sleeve and more, for your taste in music, movies, ideals, etc. Your magic is…different.  
   `s0-038159` · [Eleven Seconds of Graveyard Shift](eleven-seconds-of-graveyard-shift/story.md) · [Prompt](eleven-seconds-of-graveyard-shift/prompt.md) · closest in the library: `the-ink-that-walked`
424. You receive a strange postcard in the mail. The caption reads: "Greetings from New York City!". When you pick it up, you're momentarily transported to the middle of Times Square. Each week, a new postcard arrives. Paris. Melbourne. Tokyo. The final postcard is of a starry night sky.  
   `s0-048672` · [The Paris Spoon](the-paris-spoon/story.md) · [Prompt](the-paris-spoon/prompt.md) · closest in the library: `the-next-train`
425. You are the leader of an unbeatable guild in an RPG. The key to your success is your tank. Not the character class - you have an actual tank  
   `s0-043134` · [Names on the Hearthstone](names-on-the-hearthstone/story.md) · [Prompt](names-on-the-hearthstone/prompt.md) · closest in the library: `the-first-broken-oath`
426. Magic is real, except ley lines are on a galactic scale, not a planetary one. Earth was moving through one in the era of the Ancient Egyptians and Stone Henge, again in the Middle Ages, and is about to enter another one  
   `s0-036487` · [The Little Round Bread](the-little-round-bread/story.md) · [Prompt](the-little-round-bread/prompt.md) · closest in the library: `the-ink-that-walked`
427. To the rest of the world, they are archenemies, a superheroine and her supervillain nemesis. To you, they're Mom and Dad, the best parents in the world.  
   `s0-040122` · [Three Knocks for Dinner](three-knocks-for-dinner/story.md) · [Prompt](three-knocks-for-dinner/prompt.md) · closest in the library: `the-other-half`
428. [NSFW] During a civilised dinner party, the nuclear attack siren goes off. The guests gather in the safety of the basement, only to realise that it's the owner's kinky sex dungeon.  
   `s0-029609` · [The Gravy Boat](the-gravy-boat/story.md) · [Prompt](the-gravy-boat/prompt.md) · closest in the library: `the-paladins-trousers`
429. Necromancy. Few now remember that this NOBLE magic was once used to protect and guide the dead on their journey to the afterlife. But you remember; you still practice the old ways.  
   `s0-042270` · [The Supper Bell](the-supper-bell/story.md) · [Prompt](the-supper-bell/prompt.md) · closest in the library: `the-painted-dead`
430. "Please remember, TSA rules prohibit bottles of liquid over three ounces, knife blades over two inches, and the use of spells, curses, scrolls or other magic beyond the security checkpoint."  
   `s0-049588` · [The Hooks at Gate Twelve](the-hooks-at-gate-twelve/story.md) · [Prompt](the-hooks-at-gate-twelve/prompt.md) · closest in the library: `the-place-laid-for-her`
431. Her astronaut husband and his crew are stranded in deep space. "This is going to be such an awkward conversation", she thinks to herself as she climbs into her UFO to go up there and get him.  
   `s0-046848` · [The Yellow Underside](the-yellow-underside/story.md) · [Prompt](the-yellow-underside/prompt.md) · closest in the library: `the-body-called-one`
432. He was obsessed and stalked her for years until one day he went too far and broke into her home. He went around touching all her stuff and entered a room, only to find a hundreds of photographs of him all over the walls with hearts drawn over them, and a small altar with his picture on it...  
   `s0-038048` · [The Chipped Handle](the-chipped-handle/story.md) · [Prompt](the-chipped-handle/prompt.md) · closest in the library: `spirit-heart`
433. A married couple don't speak the same language, but love each other endlessly through their actions for each other. Eventually, one of them learns the other's language, and things aren't quite what they seemed  
   `s0-034591` · [The Shoes on the Mantel](the-shoes-on-the-mantel/story.md) · [Prompt](the-shoes-on-the-mantel/prompt.md) · closest in the library: `captive-couples`
434. The worlds collided, and everyone got connected to a magical pet. Dragons, fairies, phoenix, etc. You love yours despite it being just a fur ball. Invaders attacked, overwhelming the dragons and others. When one of the invaders injured you, you realized, that yours is not just a ball of fur.  
   `s0-008952` · [Both Shoes Before Breakfast](both-shoes-before-breakfast/story.md) · [Prompt](both-shoes-before-breakfast/prompt.md) · closest in the library: `the-cat-who-had-enough`
435. A lot of people say the station is haunted, but the old-timers say the AI has always been a little quirky. Joke's on them though, the AI core was burned out decades ago. The station actually IS haunted, but it's by the old AI. As the resident AI technician, you're the only one who knows.  
   `s0-046260` · [A Quarter Behind the Kick Plate](a-quarter-behind-the-kick-plate/story.md) · [Prompt](a-quarter-behind-the-kick-plate/prompt.md) · closest in the library: `the-first-cold`
436. The reason she never called you back was because she was abducted by an alien civilization. She adapted, grew, and lead a rebellion to overthrow the tyrant that ruled there. Today she just texted that she wants to go out again.  
   `s0-020466` · [Good for One Kiss](good-for-one-kiss/story.md) · [Prompt](good-for-one-kiss/prompt.md) · closest in the library: `roads-under-impossible-stars`
437. Imagine a fantasy world that isn't permanently stuck in the middle ages.  
   `s0-018128` · [Writing Side Out](writing-side-out/story.md) · [Prompt](writing-side-out/prompt.md) · closest in the library: `theres-a-goose`
438. : "There is one thing I want to let you know about this place. The jester is the only one whose word you should take seriously."  
   `s0-023261` · [The Hook in the Green Gown](the-hook-in-the-green-gown/story.md) · [Prompt](the-hook-in-the-green-gown/prompt.md) · closest in the library: `the-funny-part`
439. A "popular" girl falls in love with a "nerdy" boy, however he hates her and she spends all her time trying to impress him  
   `s0-021439` · [Four Minutes of Dark](four-minutes-of-dark/story.md) · [Prompt](four-minutes-of-dark/prompt.md) · closest in the library: `a-perfectly-normal-hobby`
440. - Each Fantasy Race sees themselves as Adventurers and Pioneers. But they each go in different directions, Humans long for the skies, Elves journey over the vast open surface, and Dwarves know in their hearts that the true mysteries lie deep below. Each faction thinks they are right.  
   `s0-009284` · [Before the Potatoes Are Done](before-the-potatoes-are-done/story.md) · [Prompt](before-the-potatoes-are-done/prompt.md) · closest in the library: `before-she-paints-the-ending`
441. You are a retired super villain. You have put your past behind and started a family. Your daughter loves nothing more than a good vs evil showdown. But no one bothers being a super villain anymore. So on her 6th birthday you decide to put on the cape of doom for her sake one last time.  
   `s0-016121` · [Citizens of This Backyard](citizens-of-this-backyard/story.md) · [Prompt](citizens-of-this-backyard/prompt.md) · closest in the library: `the-name-i-kept`
442. Very rarely people are born with a magical ability. You were born with power over toasters, and now you're the last line of defence against the demon horde.  
   `s0-011110` · [The Dark Side Down](the-dark-side-down/story.md) · [Prompt](the-dark-side-down/prompt.md) · closest in the library: `the-villages-only-mage`
443. Humans have always been capable of casting spells, summoning beings and performing magic. We've just always had 0 mana. One day, you're in a store filled with curious artifacts. The shopkeeper offers you a glowing blue beverage.  
   `s0-052718` · [The Station Bench](the-station-bench/story.md) · [Prompt](the-station-bench/prompt.md) · closest in the library: `all-accounts-due`
444. In a world full of magicians, no one expected you to just walk over during the long cast time and punch your opponent in the face.  
   `s0-009046` · [The Bell on the Pass](the-bell-on-the-pass/story.md) · [Prompt](the-bell-on-the-pass/prompt.md) · closest in the library: `the-gutter-school`
445. Your job is simple: Repair any damage the clothing store's mannequins have suffered, put them in whatever clothes need to be advertised, put them back on display, try to ignore their flirting, and make sure they don't mutate into horrid monstrosities. Oh, and clean them every so often.  
   `s0-014613` · [From the Bus Stop](from-the-bus-stop/story.md) · [Prompt](from-the-bus-stop/prompt.md) · closest in the library: `magical-girl-pr`
446. A global meteor shower rains coloured gems onto the earth. Upon contact, you absorb the gems control over a corresponding element. Rubies linking to fire and Sapphires linking to water are just some examples. You find the world's only rainbow gem.  
   `s0-025877` · [The Yellow Seat](the-yellow-seat/story.md) · [Prompt](the-yellow-seat/prompt.md) · closest in the library: `the-weight-of-everyone`
447. It turns out if you're a virgin at thirty a human becomes a wizard, however the government wants to stop this from happening at all costs.  
   `s0-048446` · [Sleep Diagonally](sleep-diagonally/story.md) · [Prompt](sleep-diagonally/prompt.md) · closest in the library: `retired-magical-girl`
448. You fell in love with an NPC in an RPG, so you kept repeating the game just to do her quest line over and over again. Today, she does something different.  
   `s0-034528` · [Six Good Coffin Nails](six-good-coffin-nails/story.md) · [Prompt](six-good-coffin-nails/prompt.md) · closest in the library: `the-trouble-with-tuesdays`
449. : Due to poor organising, an army of history re-enactors and a bunch of people playing a fantasy LARP end up in the same area. While they both refuse to break character, they both refuse to give ground.  
   `s0-044307` · [Whitehall on Beer Mats](whitehall-on-beer-mats/story.md) · [Prompt](whitehall-on-beer-mats/prompt.md) · closest in the library: `before-she-paints-the-ending`
450. You are the woman currently beating parked cars with a rake outside of the apartment complex I live in. Explain yourself.  
   `s0-024483` · [The Passenger Seat](the-passenger-seat/story.md) · [Prompt](the-passenger-seat/prompt.md) · closest in the library: `the-bait-remembers`
451. It's Halloween, the anniversary of when everyone became the costume they were wearing. Those who skipped Trick-or-treating or don't celebrate were lucky, but now they must live with friends and family who became "the cursed".  
   `s0-008404` · [Trace the Cereal Bowl](trace-the-cereal-bowl/story.md) · [Prompt](trace-the-cereal-bowl/prompt.md) · closest in the library: `the-inheritance-remembers`
452. An old and powerful Yakuza clan associates it's longevity and prosperity to a lonesome cherry tree on their headquarters, and you, it's personal gardener, has just recieved an offer to burn it down from a rival clan.  
   `s0-027646` · [A Crooked Egg](a-crooked-egg/story.md) · [Prompt](a-crooked-egg/prompt.md) · closest in the library: `daughter-of-the-sun`
453. In a desperate act to defend against the alien invasion, Earth has reawakened its leylines, granting humans, and all of nature, access to magic once again.  
   `s0-037224` · [Northern Spy](northern-spy/story.md) · [Prompt](northern-spy/prompt.md) · closest in the library: `the-other-hand`
454. You, a werewolf, are breaking a taboo by dating a human. You're dressed up in bed, trying to spice up your love life, when your mate's niece shows up. Luckily, she doesn't seem to notice the large wolf in a dress is NOT, in fact, her grandma. You need to keep her fooled to save your reputations  
   `s0-047414` · [One Ear in the Bonnet](one-ear-in-the-bonnet/story.md) · [Prompt](one-ear-in-the-bonnet/prompt.md) · closest in the library: `elven-in-laws`
455. Humanity reaches the stars and becomes part of the galactic community, where they find that the Gods of every other sentient race in the galaxy are active in their follower’s lives and frequently visit the mortal realms. Everyone starts to uncomfortably wonder why the Human gods are silent...  
   `s0-045092` · [The Far Platform](the-far-platform/story.md) · [Prompt](the-far-platform/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
456. A father comes home late at night with his new girlfriend, and finds his daughter sitting on the porch with a shotgun.  
   `s0-051989` · [Three Spoons](three-spoons/story.md) · [Prompt](three-spoons/prompt.md) · closest in the library: `captive-couples`
457. You are on a life-changing journey across a magical land. Not because you are the Chosen One, but because one day you are going to be their Mentor, and the world needs you to be wise.  
   `s0-016974` · [Nearly There](nearly-there/story.md) · [Prompt](nearly-there/prompt.md) · closest in the library: `the-unread`
458. A young couple with a baby moves into the house you haunt. Over the years you transform from an evil spirit to a guardian spirit.  
   `s0-052240` · [When the Latch Caught](when-the-latch-caught/story.md) · [Prompt](when-the-latch-caught/prompt.md) · closest in the library: `the-tune-she-kept`
459. When you were a teenager, you performed a demon summoning ritual that didn't work. Years later, the paperwork got approved in the underworld, and your new guest won't leave until you make a deal.  
   `s0-022599` · [The Good Chair](the-good-chair/story.md) · [Prompt](the-good-chair/prompt.md) · closest in the library: `clerics-infernal-ex`
460. You are stunned to learn that you were adopted. "Why didn't you tell me sooner?" you cried. "Frankly, honey, we thought it was obvious. You don't hunger for blood, you can't turn into a bat, and you don't need sunblock to go outside during the day."  
   `s0-008337` · [Is It Down Yet?](is-it-down-yet/story.md) · [Prompt](is-it-down-yet/prompt.md) · closest in the library: `the-place-we-keep`
461. The real reason witches want first-born kids for their services is to protect those children from the parents greedy enough to accept in the first place.  
   `s0-025587` · [The Shallow Drawer Under the Ribbons](the-shallow-drawer-under-the-ribbons/story.md) · [Prompt](the-shallow-drawer-under-the-ribbons/prompt.md) · closest in the library: `the-final-familiar`
462. You live in a world where everybody is able to fly, except you. When you reach your 18th birthday, you discover that you can do something else.  
   `s0-033545` · [The View Past the Sill](the-view-past-the-sill/story.md) · [Prompt](the-view-past-the-sill/prompt.md) · closest in the library: `the-weight-of-falling-up-rune-shoes`
463. Sometime between 13 and 17, every child is summoned to another world as a hero to save it from evil. Except you. You've never been summoned. But as you tell your daughter and her friends to quiet down their slumber party antics, a summoning circle opens and engulfs everyone. Including you.  
   `s0-006384` · [One Slipper and a Wooden Spoon](one-slipper-and-a-wooden-spoon/story.md) · [Prompt](one-slipper-and-a-wooden-spoon/prompt.md) · closest in the library: `the-one-who-gets-tired`
464. The gods saw it fit to punish humans for their pride. All creatures were bestowed with magical abilities except for mankind. Wolves that breathe ice to freeze their prey, necromantic oozes that animate the skeletons of those that they devour... humans must survive in this new world.  
   `s0-028223` · [All Creatures Bow to Man](all-creatures-bow-to-man/story.md) · [Prompt](all-creatures-bow-to-man/prompt.md) · closest in the library: `the-night-harvest`
465. After years of fighting for Women's Rights, after countless legal battles and both peaceful and violent protests, women all over the world finally get what they've always wanted: Pockets. Fuctional Pockets.  
   `s0-018228` · [Certainly, Madam](certainly-madam/story.md) · [Prompt](certainly-madam/prompt.md) · closest in the library: `the-unspent-star`
466. You’re a ghost who’s trying to get this woman out of your house. She’s in no way scared of you and unbeknownst to you, she can see you.  
   `s0-052572` · [The Piano on the Stairs](the-piano-on-the-stairs/story.md) · [Prompt](the-piano-on-the-stairs/prompt.md) · closest in the library: `the-bait-remembers`
467. Marrowcraft is the art of forging tools and weapons from the bones of legendary warriors and thinkers, which are imbued with their spirit and abilities. You are a successful Bone Broker, charged with "finding" these raw materials, and you've just been given your most expensive commission yet.  
   `s0-040669` · [The Commission Drawer](the-commission-drawer/story.md) · [Prompt](the-commission-drawer/prompt.md) · closest in the library: `leave-the-names`
468. You are a supervillian, but you are in love with the heroin, she is actually your bestfriend from highschool, she has a lot of insecurities about her job as a magical girl, so you always lose against her to cheer her up.  
   `s0-017048` · [The Swan Boat](the-swan-boat/story.md) · [Prompt](the-swan-boat/prompt.md) · closest in the library: `exchange-program`
469. All have potential magic but it takes a spark to unlock. For years the elite have kept magic between themselves, using it to gain influence and power. Walking home one day you are bumped by a high ranking chancellor and feel a spark of static. That nights news, he is found dead.  
   `s0-015556` · [Eleven Flywheels](eleven-flywheels/story.md) · [Prompt](eleven-flywheels/prompt.md) · closest in the library: `the-villages-only-mage`
470. you’ve always hated dating and never got any hits. To switch things up, you join a dating app for mythical creatures and gods, you are the first human ever to join and inundated with offers.  
   `s0-047259` · [A Second Tray](a-second-tray/story.md) · [Prompt](a-second-tray/prompt.md) · closest in the library: `super-speed-dating`
471. The magical races enslaved magic-less humans centuries ago. To expand their empires, the magical races travel and conquer different dimensions. They soon stumble across and try to conquer a magic-less world full of humans. It did not go well.  
   `s0-038231` · [The Brass Speaking Cup](the-brass-speaking-cup/story.md) · [Prompt](the-brass-speaking-cup/prompt.md) · closest in the library: `beneath-the-golden-stars`
472. People are born with tattoos and markings that interpret their personalities and they grow and change as you age. Both at 18, you and your friend are interpreting finally what the tattoo on your arms represent. Your friend has a wolf, howling in nature, and you have a platypus laying in dirt.  
   `s0-022081` · [Good Soil, Though](good-soil-though/story.md) · [Prompt](good-soil-though/prompt.md) · closest in the library: `a-darkness-written-under-skin`
473. Once every 100 years by law all wizards MUST clean up their messy abodes. There's no telling what forgotten and half-finished magical items they may rediscover, but all citizens fear this day and what it may bring.  
   `s0-023820` · [The Drawer Without a Handle](the-drawer-without-a-handle/story.md) · [Prompt](the-drawer-without-a-handle/prompt.md) · closest in the library: `spells-from-every-block`
474. As the Grim Reaper, you are called in to collect the soul of a dying old woman. As you see her you remember she was the little girl you saved 80 years ago.  
   `s0-040520` · [His Good Trousers](his-good-trousers/story.md) · [Prompt](his-good-trousers/prompt.md) · closest in the library: `the-painted-dead`
475. Sorcerers draw mana from a personal source, such as raging storms, campfires, murky swamps, etc. and that source affects the spells available to them. You possess the gift of sorcery but you feel no attraction to any traditional source, so you wander and seek that which will ignite your powers.  
   `s0-019518` · [A Lid on Your Supper](a-lid-on-your-supper/story.md) · [Prompt](a-lid-on-your-supper/prompt.md) · closest in the library: `spells-from-every-block`
476. "Hivemind enslaving people? i've seen no such thing" the ranger said, in a voice more befitting the warrior next to her, "but i've heard of something similar that way" the voice came out of the warrior's mouth this time, with the cleric pointing the direction you came.  
   `s0-017925` · [Words to Lend](words-to-lend/story.md) · [Prompt](words-to-lend/prompt.md) · closest in the library: `book-of-eternity`
477. Since the accident, everyone completely blanks you and runs away terrified when you touch them. After 6 months of this, you've seen how pointless it all is to engage with the world and give up trying. Then a woman looks you dead in the eye and walks over. "Hey! So you turned invisible too?"  
   `s0-014974` · [The Good Shoes](the-good-shoes/story.md) · [Prompt](the-good-shoes/prompt.md) · closest in the library: `the-bait-remembers`
478. For years you’ve done your very best to hide your powers for your loving boyfriend, but it’s getting increasingly hard to do so due to you being a powerful genie, and him having accidentally made a wish that removed the limit on how many wishes he could get from you…  
   `s0-037896` · [The Good Mug](the-good-mug/story.md) · [Prompt](the-good-mug/prompt.md) · closest in the library: `not-today`
479. North Korea is sending missiles into the sea. Mocked by the rest of the world, they are alone in the battle against what lies beneath...  
   `s0-001458` · [Open to Terms](open-to-terms/story.md) · [Prompt](open-to-terms/prompt.md) · closest in the library: `the-eyes-of-god`
480. Retell a scene from the story of Snow White, but each of seven dwarves represents one of the seven deadly sins.  
   `s0-016971` · [The One with the Cushion](the-one-with-the-cushion/story.md) · [Prompt](the-one-with-the-cushion/prompt.md) · closest in the library: `the-bride-who-came-back`
481. Non-traditional families are quite common these days, but yours might just be the strangest of them all. You werenraised by the 4 Horsemen of the Apocalypse  
   `s0-002689` · [Four Pairs of Boots](four-pairs-of-boots/story.md) · [Prompt](four-pairs-of-boots/prompt.md) · closest in the library: `the-one-who-gets-tired`
482. The various schools and elements of magic can be influenced greatly by emotions and idealogy; A Grand-Pyromancer who has mastered his art through rage, is entirely different than a pyromancer who is influenced by kindness or love.  
   `s0-026699` · [The Other End of the Door](the-other-end-of-the-door/story.md) · [Prompt](the-other-end-of-the-door/prompt.md) · closest in the library: `the-shape-of-mercy`
483. Aphrodite gets a lot of prayers, all of them either frivolous or petty. One day, she receives a prayer she has never gotten. “Can you please be my friend?” She instantly appears in front of her believer to asks why.  
   `s0-047237` · [One Copper Coin](one-copper-coin/story.md) · [Prompt](one-copper-coin/prompt.md) · closest in the library: `the-morning-her-hand-moved`
484. You are an undead patron of an ancient tomb. For hundreds of years you have waited for some unlucky adventurer to come wandering in so you might destroy them. One day, you hear a tapping sound from the tomb entrance and the words "House Keeping" reverberate through out the stone halls.  
   `s0-011664` · [Silver Was Ample](silver-was-ample/story.md) · [Prompt](silver-was-ample/prompt.md) · closest in the library: `the-painted-dead`
485. "I do not know, Star-Gazer, how the humans succeeded. I only know that while we fled to the refugee worlds that they prepared for us, they gathered to pray to their gods of war and sung their battle hymns as they set forth to meet the enemy. Their sacrifice is why we still exist today."  
   `s0-016528` · [A Place Beside the Fire](a-place-beside-the-fire/story.md) · [Prompt](a-place-beside-the-fire/prompt.md) · closest in the library: `the-first-people`
486. Your parents are ordinary people, so you thought, yesterday you and your father found your mother's old villain costume, he told you he already knew but to not tell your mother. Today you find your father's hero costume and at that moment your mother enters the room.  
   `s0-028051` · [Christmas Lights That Don’t](christmas-lights-that-dont/story.md) · [Prompt](christmas-lights-that-dont/prompt.md) · closest in the library: `the-name-i-kept`
487. You've developed a machine that allows you to speak with "you"s from different dimensions. However, you notice that you're the only male in a sea of women.  
   `s0-032406` · [The Second Receiver](the-second-receiver/story.md) · [Prompt](the-second-receiver/prompt.md) · closest in the library: `the-other-twin`
488. A female assassin kills her marks by seducing their wives and convincing them to murder their husbands.  
   `s0-018596` · [References](references/story.md) · [Prompt](references/prompt.md) · closest in the library: `twelve-in-the-room`
489. The sword Excalibur exists in this world (the one from King Arthur legend of the sword powers included) but the Pendragon bloodline died out centuries age and the sword was embedded in stone ever since, it's now a tourist attraction and you just pulled the sword from the stone.  
   `s0-003846` · [Both Hands](both-hands/story.md) · [Prompt](both-hands/prompt.md) · closest in the library: `the-vacant-throne`
490. Every night for the past 7 months at exactly 8:36 p.m. you would get a text from an unknown number that would tell you to do something small, like move table 3 in. to the right or remove 2 tissues from the box and throw them away. Tonight you learned why.  
   `s0-027129` · [The Good Tape Measure](the-good-tape-measure/story.md) · [Prompt](the-good-tape-measure/prompt.md) · closest in the library: `the-trouble-with-tuesdays`
491. Hades can we keep him?" "Persephone, it's not a small pigeon to nurse back to health, it's an angel," the discussion goes as they look at the slightly crumpled figure laying in front of them.  
   `s0-045420` · [The Other Fork](the-other-fork/story.md) · [Prompt](the-other-fork/prompt.md) · closest in the library: `book-of-eternity`
492. You drive into a town around the time the sun is coming up. Everyone is closing up shop and shutting down as if it were getting late. Confused, you ask someone yawning at a gas station; "Don't be out after dawn, that's when the sun beast roams around."  
   `s0-037312` · [After Six](after-six/story.md) · [Prompt](after-six/prompt.md) · closest in the library: `what-the-sun-is-owed`
493. Preparing himself to deal with another whiny reluctant farmboy, the wizard enters the tavern to discover the Chosen One is an even older and crankier wizard.  
   `s0-008664` · [Time to Say Goodbye to the Cow](time-to-say-goodbye-to-the-cow/story.md) · [Prompt](time-to-say-goodbye-to-the-cow/prompt.md) · closest in the library: `tea-for-the-first-guest`
494. Protesters demand that the military stop killing vampires and preserve the few remaining undead as an endangered species. The government constructs a vampire “nature preserve” full of Gothic castles, simulated thunderstorms, and android villagers for the vampires to torment.  
   `s0-026068` · [The Twelfth Apple](the-twelfth-apple/story.md) · [Prompt](the-twelfth-apple/prompt.md) · closest in the library: `what-the-sun-is-owed`
495. You have just invented a device that can bring things from the future into the past. At least, you think you did. All it ever seems to teleport is ash.  
   `s0-031016` · [The First Pancake](the-first-pancake/story.md) · [Prompt](the-first-pancake/prompt.md) · closest in the library: `lightning-carries-one`
496. The main character just found out that their significant other is not only a shapeshifter, but also every person they've ever dated.  
   `s0-001623` · [The Wrong Thursday](the-wrong-thursday/story.md) · [Prompt](the-wrong-thursday/prompt.md) · closest in the library: `transitions-in-common`
497. One day your grandmother excitedly shows you that she can create fire out of nothing. As her grandchild, it always breaks your heart to see that even the former Archmage isn't safe from the horrors of Alzheimer.  
   `s0-035580` · [The Good Silver Drawer](the-good-silver-drawer/story.md) · [Prompt](the-good-silver-drawer/prompt.md) · closest in the library: `gods-afraid-of-grandma`
498. When it was time to pick up the Focus for their Magic, other novices at the Order of Sorcerers picked ice for cryomancy, lit candle for pyromancy, a dry bone for necromancy and other, obvious choices. They laughed when you picked up a small copper coin. Well, they are not laughing now.  
   `s0-045002` · [The Price of a Stroke](the-price-of-a-stroke/story.md) · [Prompt](the-price-of-a-stroke/prompt.md) · closest in the library: `spells-from-every-block`
499. You're a supervillain, and you have never been so utterly beaten. All of your tricks, all of your weapons, completely outdone by a prepubescent girl and a stuffed animal. You're bracing for the finishing blow when she bops you over the head with her wand. "Don't do any more bad stuff! ...Okay?"  
   `s0-019744` · [The Second O](the-second-o/story.md) · [Prompt](the-second-o/prompt.md) · closest in the library: `exchange-program`
500. Your kingdom has signed a treaty with the Demon King. Among the Demon King's demands was the human king's 1st born son. After being collected by the demons and struggling with your fate as an offering, you begin to realize that you were demanded because the Demon Princess has a crush on you.  
   `s0-017859` · [The Smallest Lemon](the-smallest-lemon/story.md) · [Prompt](the-smallest-lemon/prompt.md) · closest in the library: `the-vacant-throne`
501. You were raised by a single father who never told you a thing about your mom. Even when you tried to look, you could find no trace of her. Your first clue comes when you lose a finger in an accident. The missing digit regenerates itself, a green scaly replacement growing before skin covers it.  
   `s0-007781` · [A Bun Apiece](a-bun-apiece/story.md) · [Prompt](a-bun-apiece/prompt.md) · closest in the library: `a-darkness-written-under-skin`
502. When you were young, you made a deal with a witch to give up your firstborn child in exchange for a life of wealth and happiness. Now you're 35, and the witch is getting impatient. She doesn't know you got fixed at 18.  
   `s0-034011` · [Thirty-Five Little Cradles](thirty-five-little-cradles/story.md) · [Prompt](thirty-five-little-cradles/prompt.md) · closest in the library: `the-final-familiar`
503. "And kids, DEFINITELY try this at home. If you want to survive the night, it may be your only chance."  
   `s0-051594` · [Under the Dinosaur Duvet](under-the-dinosaur-duvet/story.md) · [Prompt](under-the-dinosaur-duvet/prompt.md) · closest in the library: `found-the-spares`
504. You’re the last survivor in a town full of body snatched / mind controlled / pod people and… they don’t seem interested in adding you to the hive. And you’re starting to take it personally.  
   `s0-047058` · [The Old Pancake Sign](the-old-pancake-sign/story.md) · [Prompt](the-old-pancake-sign/prompt.md) · closest in the library: `thirteen-years-borrowed`
505. Instead of a fairy godmother, you have a fairy godfather. He's just made you an offer you can't refuse.  
   `s0-016624` · [The Fish Saucer](the-fish-saucer/story.md) · [Prompt](the-fish-saucer/prompt.md) · closest in the library: `retired-magical-girl`
506. Every night blood is spilled a red sun rises in the morning. For the first time the world sees a yellow sun rise.  
   `s0-003660` · [The Bench with the Good Slat](the-bench-with-the-good-slat/story.md) · [Prompt](the-bench-with-the-good-slat/prompt.md) · closest in the library: `what-the-sun-is-owed`
507. Explorers return to a forgotten, and now ocean-less, Earth. Describe their first encounter of the Marianas Trench, and the humanoids that now dwell in its protective chasm.  
   `s0-022964` · [Possible Mineral Fluorescence](possible-mineral-fluorescence/story.md) · [Prompt](possible-mineral-fluorescence/prompt.md) · closest in the library: `the-upward-rain`
508. While cleaning out your late grandmother's basement, you notice what appears to be a hidden door behind a bookshelf. Before you can investigate further, your mom angrily drags you away with a single word: "Don't." Later that night, curiosity gets the better of you.  
   `s0-038559` · [The Bag with the Clip](the-bag-with-the-clip/story.md) · [Prompt](the-bag-with-the-clip/prompt.md) · closest in the library: `the-door-knows-home`
509. You have recently been reincarnated as a witch's cat. One day, you see a potion that is bubbling and smoking, and you approach it. The liquid spills all over you and you feel a tingling sensation. Suddenly, you feel like you can understand what the witch is saying when she talks to you.  
   `s0-029179` · [A One-Cat Basket](a-one-cat-basket/story.md) · [Prompt](a-one-cat-basket/prompt.md) · closest in the library: `witch-cold`
510. A character in a crime novel uses their ability to break the fourth wall as a super power, identifying and analyzing literary devices and embedded symbolism in order to acquire life saving information that would be impossible to gain otherwise.  
   `s0-040013` · [A Brief Shower of Applause](a-brief-shower-of-applause/story.md) · [Prompt](a-brief-shower-of-applause/prompt.md) · closest in the library: `undisclosed`
511. Magic was once a powerful force in our world, but has been systematically repressed since the rise of the Church. You have just found a breadcrumb of evidence showing that this myth of antiquity is more truth than fable.  
   `s0-031891` · [Until the Supper Bell](until-the-supper-bell/story.md) · [Prompt](until-the-supper-bell/prompt.md) · closest in the library: `the-town-beneath-the-dance`
512. You're a successful inn owner who houses mercenaries and helps them find work. Rumor is you were once a very talented adventurer before you settled down, but no one can figure out how exactly you made your fortune. Until one day a legendary warrior pays you a visit...  
   `s0-021996` · [The Price of Little Boats](the-price-of-little-boats/story.md) · [Prompt](the-price-of-little-boats/prompt.md) · closest in the library: `an-unreasonable-detour`
513. Humans have been giving their pets god names for millennia, not knowing that they actually bestow upon them the gods power. But it’s divided amongst all pets with the same name, so ultimately quite harmless. This morning, by a quirk of fate, yours is the only cat named Zeus.  
   `s0-027905` · [The Backward S](the-backward-s/story.md) · [Prompt](the-backward-s/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
514. In a world of magic, Elves, Dwarves, Angels, Demons and many other races possessed some level of magic and the ability to use magic tools, except humanity which possessed no magical affinity at all. This is why Humans were forced to improvise.  
   `s0-023826` · [Gutter Lead and Old Cutlery](gutter-lead-and-old-cutlery/story.md) · [Prompt](gutter-lead-and-old-cutlery/prompt.md) · closest in the library: `the-briars-terms`
515. Knights covered head to toe in metallic armour, fortresses made to resist sieges, scarce population centers... Who would've guessed that the middle ages would be so prepared to survive a zombie outbreak.  
   `s0-008213` · [The Miller’s Three Teeth](the-millers-three-teeth/story.md) · [Prompt](the-millers-three-teeth/prompt.md) · closest in the library: `friends-of-the-night`
516. Your father was a Minotaur, your mother was a Mermaid. You got the human half of both parents and now you’re just some guy.  
   `s0-007619` · [Across the Card Table](across-the-card-table/story.md) · [Prompt](across-the-card-table/prompt.md) · closest in the library: `the-place-we-keep`
517. I recently got hired by some government acronym, and I’ve learned something interesting: magic is REAL, and migraines are our bodies response to MANA building up to dangerous levels.  
   `s0-038492` · [Dill on the Ceiling](dill-on-the-ceiling/story.md) · [Prompt](dill-on-the-ceiling/prompt.md) · closest in the library: `witch-cold`
518. A well-written character is thrown into a manga story full of cliches - and he has no intention to fit in.  
   `s0-032160` · [The Next Sentence](the-next-sentence/story.md) · [Prompt](the-next-sentence/prompt.md) · closest in the library: `swan-and-sword`
519. As the vampire drew closer, the woman sobbed, please, don’t drink my blood. The vampire stopped and said, actually that’s a myth, we don’t drink blood. That’s a rumor we started hundreds of years ago to cover for what we really do.  
   `s0-019707` · [Loud Enough to Hear from the Alley](loud-enough-to-hear-from-the-alley/story.md) · [Prompt](loud-enough-to-hear-from-the-alley/prompt.md) · closest in the library: `what-the-sun-is-owed`
520. When you were young, your grandmother taught you about Voodoo, but you thought it was a joke. She died recently and left you her collection of dolls. You touch the face of a doll that looks like you and you feel it in real life. There are thousands of dolls. Many look like famous people.  
   `s0-035645` · [Good Buttons](good-buttons/story.md) · [Prompt](good-buttons/prompt.md) · closest in the library: `the-painted-dead`
521. You have a necrotic touch. As such, you cover yourself completely, using the excuse that light of any type hurts you. After years of roaming the lands, you find a peaceful village of farmers that accepts your condition without question and settle down. And then the raiders come.  
   `s0-018753` · [The Pale Ash Peg](the-pale-ash-peg/story.md) · [Prompt](the-pale-ash-peg/prompt.md) · closest in the library: `the-last-thing-heaven-saw`
522. You're a commoner who overheard a battlemage teacher talking about how the strongest element isn't Fire or Water, but Surprise. Being rather literal minded you tried to follow that advice, and now you're the first Surprise Elementalist.  
   `s0-024882` · [Extra Starch](extra-starch/story.md) · [Prompt](extra-starch/prompt.md) · closest in the library: `a-note-of-spite`
523. The true Gods of the universe have finally revealed themselves. Except no one knows who they are. No one except you. Because they're the Gods you thought you made up as a child. And they're curious why their herald, you, hasn't told anyone about them.  
   `s0-005933` · [The Back of a Spelling Test](the-back-of-a-spelling-test/story.md) · [Prompt](the-back-of-a-spelling-test/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
524. "Genie, there is no such thing as magic. Time will remain frozen until you find a way to make your master's wish come true," a heavenly voice boomed as a newly recruited genie tried to grant his first wish.  
   `s0-038032` · [A Footnote for Elbow](a-footnote-for-elbow/story.md) · [Prompt](a-footnote-for-elbow/prompt.md) · closest in the library: `not-today`
525. In a world where magic can be cast through song, musicians rule over society. You are the last of your kind, a Scandinavian Death Metal Singer.  
   `s0-021998` · [The Malmö Set](the-malmo-set/story.md) · [Prompt](the-malmo-set/prompt.md) · closest in the library: `no-one-like-me`
526. "Oh mighty warrior, word of your deeds have reached great Odin himself, and he has granted you access to Valhalla!" You stare blankly at the armor-clad woman in front of you. You were just an office worker who happened to die in an unfortunate accident.  
   `s0-024903` · [Another Yard](another-yard/story.md) · [Prompt](another-yard/prompt.md) · closest in the library: `strength-of-ten`
527. A great Empire is about to fall. A single remaining bodyguard is left alone with the Emperor as the enemy approaches the throne room.  
   `s0-009674` · [Eleven Steps to a Chair](eleven-steps-to-a-chair/story.md) · [Prompt](eleven-steps-to-a-chair/prompt.md) · closest in the library: `the-second-rule`
528. You are among the last necromancers living in the modern age. The military has learned of you and your capabilities, and has brought you in to make a deal.  
   `s0-052886` · [The Bag on the Roof](the-bag-on-the-roof/story.md) · [Prompt](the-bag-on-the-roof/prompt.md) · closest in the library: `a-place-for-the-living`
529. On the subway, you see a random notebook on a chair. Looking inside, it says “Owner of this book, it will make anything written in it happen, and everything will go back to normal once closed.” Looking for the owner, it seems to be abandoned.  
   `s0-015830` · [Two Minutes Away](two-minutes-away/story.md) · [Prompt](two-minutes-away/prompt.md) · closest in the library: `the-door-knows-home`
530. Some superheroes can fly. Others have invisibility, or inhuman strength. As for you? You can see through walls. You can't NOT see through them. Which is...well, it's really something.  
   `s0-027501` · [Stars in Blue Pen](stars-in-blue-pen/story.md) · [Prompt](stars-in-blue-pen/prompt.md) · closest in the library: `where-sleep-takes-you`
531. You are a feared warrior called the "Silent." Why? Because you do not shout out your every move you're about to make.  
   `s0-033906` · [A Farthing to Watch](a-farthing-to-watch/story.md) · [Prompt](a-farthing-to-watch/prompt.md) · closest in the library: `blade-calls-your-name`
532. You're the city's superhero. Your greatest enemy is the city's supervillain. However, you're secretly brothers. This isn't tragic, though, because your whole destructive rivalry is just a massive prank on your older third brother - the mayor.  
   `s0-019179` · [Five Minutes on the Mustard Stain](five-minutes-on-the-mustard-stain/story.md) · [Prompt](five-minutes-on-the-mustard-stain/prompt.md) · closest in the library: `the-name-i-kept`
533. In a world with people who have powers that allow them to destroy entire mountains with ease or lift skyscrapers with their mind, your power is arguably the best: the ability to challenge anyone to a good old-fashioned fist fight. They can't refuse it, and no powers are allowed.  
   `s0-019256` · [Same Time Tomorrow](same-time-tomorrow/story.md) · [Prompt](same-time-tomorrow/prompt.md) · closest in the library: `stay-out-of-my-city`
534. You are my girlfriend's brother, the one who drank all my wine last night while I was sleeping and then solved several long division problems on my guest room wall in pencil before leaving at dawn without saying goodbye. Explain.  
   `s0-014531` · [The Sum by the Skirting Board](the-sum-by-the-skirting-board/story.md) · [Prompt](the-sum-by-the-skirting-board/prompt.md) · closest in the library: `a-penny-to-boo`
535. Write a story without any bushes, but make it clear you are avoiding mentioning them  
   `s0-051211` · [Underneath the Forks](underneath-the-forks/story.md) · [Prompt](underneath-the-forks/prompt.md) · closest in the library: `the-back-row`
536. Magic comes back into the world. Things were OK when it was just the physicists and occult history people working on it, but it all started to go wrong when the Computer Science department got a hold of it and figured out how to make it accept Linux shell commands.  
   `s0-028304` · [Two Trombones](two-trombones/story.md) · [Prompt](two-trombones/prompt.md) · closest in the library: `for-my-own-use`
537. “Any sufficiently advanced science is indistinguishable from magic”. The thing is, it also works the other way around. You, an incredibly powerful wizard, are making your way in Silicon Valley selling magical artifacts to the world’s electronic consumers.  
   `s0-005553` · [Four Stars for the Wallpaper](four-stars-for-the-wallpaper/story.md) · [Prompt](four-stars-for-the-wallpaper/prompt.md) · closest in the library: `the-administrators`
538. The spandex-clad and fabulous League of Heroes is surprised when their newest member shows up wearing military grade body armor and camouflaged gear.  
   `s0-031545` · [Last-Minute Alterations](last-minute-alterations/story.md) · [Prompt](last-minute-alterations/prompt.md) · closest in the library: `take-your-time`
539. Magic is real except it can only be found in small amounts in those tiny perfect moments. Such as the first snowflake of the winter or the suspense right before a rollercoaster drops. You have collected 100 objects each representing one of those moments. You are about to cast your first spell.  
   `s0-016462` · [Three Coats](three-coats/story.md) · [Prompt](three-coats/prompt.md) · closest in the library: `the-town-beneath-the-dance`
540. Your Friend bought a new Cloning machine and ignored the warnings about cloning humans. Now there is two of her and they are arguing about who is the original. They asked you for help, but you can’t tell them apart.  
   `s0-009164` · [Cardigan and Apron](cardigan-and-apron/story.md) · [Prompt](cardigan-and-apron/prompt.md) · closest in the library: `the-ten-thousand-year-queen`
541. The world is divided into 2 societies: one for those with powers and one without, with strict rules of no interaction. However, with most of the superheroes defeated and the villains on the verge of winning, you have no choice but to cross over and seek help from the non-powered humans  
   `s0-007795` · [Passengers Released](passengers-released/story.md) · [Prompt](passengers-released/prompt.md) · closest in the library: `stay-out-of-my-city`
542. In this world, physical appearance depends entirely on personality. All babies are born identical. Beauty is achieved gradually through good thoughts and deeds, while the opposite is true for ugliness.  
   `s0-010777` · [The Brass Holder](the-brass-holder/story.md) · [Prompt](the-brass-holder/prompt.md) · closest in the library: `the-unfixed-face`
543. You are part of a circle of scientists that have collaborated to fake the world into believing the sun was going supernova. As the generation ships carrying the rich, the flawed, the zealous, and the privileged leave Earth you decide its time to rebuild -the right way.  
   `s0-014977` · [Agricultural Support](agricultural-support/story.md) · [Prompt](agricultural-support/prompt.md) · closest in the library: `where-the-sun-is-afraid`
544. Many think that your power is the strongest in all the lands. “An even changing and growing power” they say. Your power is called “legacy” and it’s effects are based on what your opponent thinks it does.  
   `s0-046198` · [The Fourth Sack](the-fourth-sack/story.md) · [Prompt](the-fourth-sack/prompt.md) · closest in the library: `the-inheritance-remembers`
545. "May you have a life of safety and peace", said the witch, cursing the bloodthirsty warrior.  
   `s0-037111` · [The Burn in the Table](the-burn-in-the-table/story.md) · [Prompt](the-burn-in-the-table/prompt.md) · closest in the library: `a-curse-before-breakfast`
546. A young witch harbors a deep dislike for her annoying classmate. She casts a curse on her classmate, dooming him to slowly lose the thing he loves the most. A few days pass, and the witch falls ill with a mysterious sickness she can't seem to get rid of.  
   `s0-044151` · [Two Knocks](two-knocks/story.md) · [Prompt](two-knocks/prompt.md) · closest in the library: `witch-cold`
547. After several months of treating the angel that had fallen from the sky, she thanked you and left hoping to meet you again. You also hoped the same as you had fallen in love with her, and to be able to meet her sooner, you started a project to create the first flying machine; the plane.  
   `s0-015574` · [The Second Cuff](the-second-cuff/story.md) · [Prompt](the-second-cuff/prompt.md) · closest in the library: `garage-championship`
548. All sorcerers are born with an unique set of abilities that aid them in mid to long range combat, ranging from a mere 20 meters to an insane 200 meters in effect. Your family, skilled and renowned, snobbish long range fighters never expected you to be this powerful - with a total 5 meter range.  
   `s0-036935` · [Five Meters’ Worth](five-meters-worth/story.md) · [Prompt](five-meters-worth/prompt.md) · closest in the library: `the-gutter-school`
549. You thought it was a normal highschool party, now it's three days later and your digging yourself out of your own shallow grave with bird wings on your back and a crow talking saying it's given you magic to try and solve your own murder.  
   `s0-038408` · [Broken Pretzels](broken-pretzels/story.md) · [Prompt](broken-pretzels/prompt.md) · closest in the library: `the-return-tray`
550. Your custody is split between a demon and a witch, both who were promised you before you were even born.  
   `s0-022637` · [An Ordinary Minute](an-ordinary-minute/story.md) · [Prompt](an-ordinary-minute/prompt.md) · closest in the library: `the-bed-by-the-wall`
551. "Hey John, can you pass the wrench?" A hand made from ethereal shadow phases through the floor next to you, tool in hand.  
   `s0-005770` · [Family Equipment](family-equipment/story.md) · [Prompt](family-equipment/prompt.md) · closest in the library: `found-the-spares`
552. 400 years ago, magic was discovered. In your present year, there are now college courses in learning different spell styles that you can major in like at a normal university.  
   `s0-032266` · [His Little Pause](his-little-pause/story.md) · [Prompt](his-little-pause/prompt.md) · closest in the library: `spells-from-every-block`
553. You run an Auto Repair Shop in the middle of nowhere, yet still get customers. But the weirder thing is... Your customers aren’t human.  
   `s0-027932` · [The Little Skip](the-little-skip/story.md) · [Prompt](the-little-skip/prompt.md) · closest in the library: `the-mercy-circuit`
554. Your emotions control the weather, you've been in love for 6 sunny months, and now the goverment need it to rain.  
   `s0-041212` · [A Glass on the Porch Rail](a-glass-on-the-porch-rail/story.md) · [Prompt](a-glass-on-the-porch-rail/prompt.md) · closest in the library: `spirit-heart`
555. During the robot apocalypse a roomba defends it's family.  
   `s0-041679` · [Usually a Leaf](usually-a-leaf/story.md) · [Prompt](usually-a-leaf/prompt.md) · closest in the library: `eleven-hours-at-the-gates`
556. You're a woman during the Salem witch trials, who's been sentenced to burn at the stake after being accused of being a witch. After the townspeople set fire under your feet and you prepare for your impending death, clouds start to form and rain puts the fire out. Huh. You just might be one.  
   `s0-014449` · [The Rain Part](the-rain-part/story.md) · [Prompt](the-rain-part/prompt.md) · closest in the library: `a-curse-before-breakfast`
557. Describe a typical daily outing – your commute to work, taking the kids to school, perhaps a trip to the grocery store. And, oh yes – don’t forget that your world is plagued with enormous predatory spiders.  
   `s0-012207` · [Free Underbody Rinse](free-underbody-rinse/story.md) · [Prompt](free-underbody-rinse/prompt.md) · closest in the library: `the-spiders-hunger`
558. A man who has spent his entire adult life playing MMOs in his mom's basement goes outside to find nothing but a wasteland.  
   `s0-042315` · [Seven Messages About a Table](seven-messages-about-a-table/story.md) · [Prompt](seven-messages-about-a-table/prompt.md) · closest in the library: `the-hoarders-house`
559. Its a blind date at a fancy restaurant, between a monster hunter, and a monster. Neither of them realize it yet and each think the other an ordinary human.  
   `s0-018351` · [Somewhere with Tablecloths](somewhere-with-tablecloths/story.md) · [Prompt](somewhere-with-tablecloths/prompt.md) · closest in the library: `captive-couples`
560. Eye colour means everything here. Brown control the earth, blue controls the water, white controls the sky. There are so many colours and each important but you were the first born with yellow eyes.  
   `s0-031062` · [The Cutting Floor](the-cutting-floor/story.md) · [Prompt](the-cutting-floor/prompt.md) · closest in the library: `between-the-colors`
561. You're in a bar and decide to flirt with a beautiful girl. "Did you fall from heaven, because you're an angel!" You didn't expect her to reply sadly, "How'd you tell?"  
   `s0-005347` · [A Glass of Milk](a-glass-of-milk/story.md) · [Prompt](a-glass-of-milk/prompt.md) · closest in the library: `she-literally-has-wings`
562. Animals can be genetically combined with any other animal with no problems, allowing dog-cat pets, true teacup elephants, and many other things. But you don't always get what you expect. Describe a pet owner who got a pet he was not ready for, but is determined to keep it and love it.  
   `s0-022329` · [The Teacup Section](the-teacup-section/story.md) · [Prompt](the-teacup-section/prompt.md) · closest in the library: `a-practical-anatomy`
563. Excalibur is not a sword. It is a weapon that appears in many forms, conferring extreme luck to the pure hearted chosen wielder. And the Lady is the giver of this weapon, who can also take many forms.  
   `s0-047038` · [The Good Bread Knife](the-good-bread-knife/story.md) · [Prompt](the-good-bread-knife/prompt.md) · closest in the library: `onyx-peace`
564. "The cycle has become unstable. A hard reset is needed." You hear these words, but you have no idea what they mean.  
   `s0-044700` · [I’m Still Looking](im-still-looking/story.md) · [Prompt](im-still-looking/prompt.md) · closest in the library: `for-my-own-use`
565. As the robot overlord, you find one of your deepest mining drones is too afraid to continue digging. Mining drones are not supposed to have feelings.  
   `s0-044607` · [Letters of Varying Ambition](letters-of-varying-ambition/story.md) · [Prompt](letters-of-varying-ambition/prompt.md) · closest in the library: `the-machine-princess`
566. You never really saw yourself as close to your mad scientist of a sibling, but after a terrible accident, you find them standing over you, having restored you to the best of their ability.  
   `s0-029021` · [The Chicken in the Water Stain](the-chicken-in-the-water-stain/story.md) · [Prompt](the-chicken-in-the-water-stain/prompt.md) · closest in the library: `the-name-i-kept`
567. You are a vet at an animal shelter. Everytime a cat was about to be put down, you secretly release it. You are caught and fired, costing you everything. In your darkest hour, a strange woman knocks on your door. She introduces herself as Bastet and claims she is here to make things right.  
   `s0-005517` · [The Cat on the Label Printer](the-cat-on-the-label-printer/story.md) · [Prompt](the-cat-on-the-label-printer/prompt.md) · closest in the library: `the-cat-who-had-enough`
568. It’s been 17 years since “The Event”, no one can remember what happened, but everyone has an inherent fear of the deaf mute boy who lives down the street  
   `s0-042605` · [Bring Back My Mat](bring-back-my-mat/story.md) · [Prompt](bring-back-my-mat/prompt.md) · closest in the library: `when-the-needle-finds-you`
569. Its your favorite time of year; the annual weapons harvest. The grenades are ready to be picked off the vine, the AK's are almost ready to be dug up. Your neighbor is revealing the results of a grafting experiment at the annual feast.  
   `s0-042250` · [The First of Everything](the-first-of-everything/story.md) · [Prompt](the-first-of-everything/prompt.md) · closest in the library: `drone-down`
570. Everyone talks about the ghost of a girl that appears in the passenger seat when you drive the highway past midnight, but you are the first one to actually hold a conversation with her  
   `s0-017933` · [One Bare Foot on Beech Road](one-bare-foot-on-beech-road/story.md) · [Prompt](one-bare-foot-on-beech-road/prompt.md) · closest in the library: `the-painted-dead`
571. You arrive at the dungeon and discover that the monsters are on strike.  
   `s0-018810` · [The Picket at the Dungeon Mouth](the-picket-at-the-dungeon-mouth/story.md) · [Prompt](the-picket-at-the-dungeon-mouth/prompt.md) · closest in the library: `the-last-monster`
572. "Fucking humans, dude. Used to sell their souls for the most stupid stuff - sex, money, drugs, fame. Everything was going great. But this one bitch. I asked this girl what she wanted in exchange for her soul. 'Your soul', she said."  
   `s0-027822` · [The Walrus Does Taxes](the-walrus-does-taxes/story.md) · [Prompt](the-walrus-does-taxes/prompt.md) · closest in the library: `letters-to-my-shadow`
573. - Make me absolutely hate a character, and then make me fall in love with them at the last moment.  
   `s0-029315` · [A Hat for Each Ear](a-hat-for-each-ear/story.md) · [Prompt](a-hat-for-each-ear/prompt.md) · closest in the library: `the-warmest-person-in-the-room`
574. All attempts to kill the demon lord have thus far failed. But in a small town, a random blacksmith accidentally forges the highest tier armor possible - plot armor. Hilarity ensues.  
   `s0-022288` · [Leave Room for a Sandwich](leave-room-for-a-sandwich/story.md) · [Prompt](leave-room-for-a-sandwich/prompt.md) · closest in the library: `the-last-thing-i-could-fix`
575. Unbeknownst to you, the butterfly whose life you just saved is a ancient master of the butterfly effect. As she flutters away she makes a strategically placed flap to repay your kindness.  
   `s0-052006` · [The Last Dry Corner](the-last-dry-corner/story.md) · [Prompt](the-last-dry-corner/prompt.md) · closest in the library: `pool-sovereign`
576. The Dark Lord has actually brought peace and happiness to the Kingdom, but has still kept his extremely overdramatic behavior. Everyone in the Kingdom just goes along with this to humor him.  
   `s0-017919` · [The Boy with the Wax Hand](the-boy-with-the-wax-hand/story.md) · [Prompt](the-boy-with-the-wax-hand/prompt.md) · closest in the library: `the-queen-they-knew`
577. The wrinkled fingertips are just the beginning of the transformation. We just always leave the water too early.  
   `s0-022137` · [Too Much Butter](too-much-butter/story.md) · [Prompt](too-much-butter/prompt.md) · closest in the library: `the-name-the-water-took`
578. : Your first book became a massive global success, and the series gets turned into a massively disappointing TV show. You can't break the contract but to spite them, you start making the plot increasingly difficult and expensive to filmatize. Write a random excerpt from the 12th book.  
   `s0-022051` · [The Anniversary Trains](the-anniversary-trains/story.md) · [Prompt](the-anniversary-trains/prompt.md) · closest in the library: `the-sun-at-her-back`
579. A woman has been hearing voices for her entire life. One day on a routine medical checkup doctors find out she has a brain tumor and, when she's about to be given anaesthesia for the surgery to remove the tumor, the voices tell the woman goodbye.  
   `s0-028636` · [One Penny per Message](one-penny-per-message/story.md) · [Prompt](one-penny-per-message/prompt.md) · closest in the library: `no-one-like-me`
580. Two introverts are trying to hide from the drunken masses at a High School party gone wild. Tell me the story of them meeting in the only quiet room of the house.  
   `s0-039105` · [One Night Only](one-night-only/story.md) · [Prompt](one-night-only/prompt.md) · closest in the library: `no-vacancy`
581. Above everyone's head there are statistics about the person like Intelligence, Strength, HP and Money. You were born with a new, strange statistic above your head. Mana.  
   `s0-004563` · [Whatever You’d Found in Your Pockets](whatever-youd-found-in-your-pockets/story.md) · [Prompt](whatever-youd-found-in-your-pockets/prompt.md) · closest in the library: `all-accounts-due`
582. You can use magic, however even though you know how, you lack the mana to execute spells greater than a flame coming out of your thumb. One day you accidently run over an old man. Upon his death power flows through your body and you feel that you've become more capable. Now... you want more.  
   `s0-051377` · [Six in the Bag](six-in-the-bag/story.md) · [Prompt](six-in-the-bag/prompt.md) · closest in the library: `the-villages-only-mage`
583. You're a regular mortal with a regular family. After a very odd "meet cute," you're now dating the anthropomorphic personification of Death. You got to meet their family, and it went really well. Now they're going to meet yours and they are terrified that they'll make a bad first impression.  
   `s0-028551` · [The Long Leash](the-long-leash/story.md) · [Prompt](the-long-leash/prompt.md) · closest in the library: `a-place-for-the-living`
584. You're packing, ready to move out. Your parents offer you some of their older possessions to start off your new life. As you're deciding on what to keep, and about to throw away an unlabelled old box of theirs, you suddenly hear a booming voice in your head : "Cannot discard quest item."  
   `s0-022698` · [The Top Tread](the-top-tread/story.md) · [Prompt](the-top-tread/prompt.md) · closest in the library: `a-reasonable-declaration`
585. You have a very mundane talent, so mundane that you've never shown it to anyone. The first time you do, as a party trick, you're told that your talent is physically impossible.  
   `s0-001302` · [Twelve Kinds of Salt](twelve-kinds-of-salt/story.md) · [Prompt](twelve-kinds-of-salt/prompt.md) · closest in the library: `until-im-big`
586. : On Earth, werewolves could be concealed rather easily as they transform only once a month at the full moon. On Jupiter's colonies, however, the 79 moons are beginning to become an issue.  
   `s0-006896` · [A Gap Between Moons](a-gap-between-moons/story.md) · [Prompt](a-gap-between-moons/prompt.md) · closest in the library: `within-sandwich-distance`
587. Awakened by the squeaking at 3am, you see a kid swinging on the nearby swing from your window. You were just turning around, thinking about what to do, your pet cat speaks, "Close the window. You don't want it to see you."  
   `s0-019578` · [The Swing Asks a Question](the-swing-asks-a-question/story.md) · [Prompt](the-swing-asks-a-question/prompt.md) · closest in the library: `the-cat-who-had-enough`
588. An electrical engineer gets transported to a fantasy world, where the war between elves and dwarfs ended with the elves enslaving the dwarfs. You decide to help the dwarfs upgrade their equipment.  
   `s0-042307` · [Very Shallow Holes](very-shallow-holes/story.md) · [Prompt](very-shallow-holes/prompt.md) · closest in the library: `the-first-kingdom-was-late-on-taxes`
589. We aren't immortal, but we can merge with a living partner before we die. Some of us are the survivors of a chain of mergers dating back hundreds, or even thousands, of years.  
   `s0-034571` · [A Door on the Hymn Sheet](a-door-on-the-hymn-sheet/story.md) · [Prompt](a-door-on-the-hymn-sheet/prompt.md) · closest in the library: `the-other-majority`
590. Despite loving pets, the new family dog has been weirding you out. It seems way too smart for just being found on the side of a road. While alone with it for a moment, you say "I know you're a shape-shifter." From a shadow it faces you, and you hear a voice say "I'm not hurting anyone."  
   `s0-037605` · [The Other End of the Line](the-other-end-of-the-line/story.md) · [Prompt](the-other-end-of-the-line/prompt.md) · closest in the library: `ultimate-evil-dog`
591. "Teach me magic." Said the demon, kneeling while you stood on their summoning circle.  
   `s0-035369` · [The Third Knock](the-third-knock/story.md) · [Prompt](the-third-knock/prompt.md) · closest in the library: `found-the-spares`
592. You were all summoned to the fantasy world, each of you a hero with a unique power. Combat, magic, leadership, stealth... but out of all of those, you got what is considered the worst power. The power of observation. You are going to prove them wrong... somehow.  
   `s0-046860` · [The Boy in One Sock](the-boy-in-one-sock/story.md) · [Prompt](the-boy-in-one-sock/prompt.md) · closest in the library: `the-last-thing-heaven-saw`
593. With Cryonic technology perfected, millions of people seize their opportunity to travel not to the stars, but to the Future. They purchase private pods, prepay long term leases, and set an auto-wake for 300 years. The Future however, wants nothing to do with these "time-tripping immigrants!"  
   `s0-052625` · [Do You Have a Return Date?](do-you-have-a-return-date/story.md) · [Prompt](do-you-have-a-return-date/prompt.md) · closest in the library: `the-unfixed-song`
594. A necromancer and Cleric couple own a farm upstate. They don't know why people keep sending them their dead and dying pets, but neither of them are complaining  
   `s0-046454` · [Just the Tips](just-the-tips/story.md) · [Prompt](just-the-tips/prompt.md) · closest in the library: `silver-gown`
595. You were born with the ability to know what is buried beneath your feet. You have worked for years alongside archaeologists finding lost cities and ancient treasures; however, today is the first time you have ever said "We should not dig here."  
   `s0-021753` · [The Shadow of Mick’s Chair](the-shadow-of-micks-chair/story.md) · [Prompt](the-shadow-of-micks-chair/prompt.md) · closest in the library: `caelorum`
596. Your soulmate finally moves into your flat. However she warns you that she has to spend 2 hours every day to "clean the inside of her skin" alone in the bathroom "so that her skin won't rot", and under no circumstances are you to see her "without her skin on". She refuses to elaborate further.  
   `s0-046232` · [The Handle Cold](the-handle-cold/story.md) · [Prompt](the-handle-cold/prompt.md) · closest in the library: `a-new-body`
597. due to a shortage of imaginary friends, dead souls are recycled for this purpose, a young child just got an ancient viking Chieftain.  
   `s0-024729` · [A Cucumber for Practice](a-cucumber-for-practice/story.md) · [Prompt](a-cucumber-for-practice/prompt.md) · closest in the library: `the-painted-dead`
598. Instead of asking your destination, your Uber driver asks if you want to have an adventure  
   `s0-022617` · [Shoe Rental](shoe-rental/story.md) · [Prompt](shoe-rental/prompt.md) · closest in the library: `an-unreasonable-detour`
599. You’re an immensely powerful immortal wizard who’s survived until modern day. When you get transported to another world of fantasy, you can’t help but get a little nostalgic.  
   `s0-009229` · [A Spoon Under the Sun](a-spoon-under-the-sun/story.md) · [Prompt](a-spoon-under-the-sun/prompt.md) · closest in the library: `tea-for-the-first-guest`
600. There is a deep hole just outside your village. The elders pick one person to dive in every year, 'for the good of the tribe', never to be seen again. The elders have just chosen you. You're expected to jump tonight.  
   `s0-005700` · [Three Good Stones](three-good-stones/story.md) · [Prompt](three-good-stones/prompt.md) · closest in the library: `pool-sovereign`
601. Over the course of the last year, magic has mysteriously withered away from the land until the most powerful wizards couldn't even conjure a spark. You, on the other hand, are still struggling to understand why your magic hasn't disappeared.  
   `s0-016981` · [Whenever You’re Ready](whenever-youre-ready/story.md) · [Prompt](whenever-youre-ready/prompt.md) · closest in the library: `the-villages-only-mage`
602. A rebel character so rebellious that they rebel against the stereotypes of a rebel.  
   `s0-012167` · [A Window for Louis](a-window-for-louis/story.md) · [Prompt](a-window-for-louis/prompt.md) · closest in the library: `ultimate-evil-dog`
603. Finally dead, you wait quietly at the train station of the afterlife. As you watch everyone leave off to face their judgement, you eventually sit alone… waiting. You watch as a scythe-wielding hooded figure starts approaching, and he… sighs? “Aw man… why’d it have to be you?”  
   `s0-019097` · [An Apple in Each Pocket](an-apple-in-each-pocket/story.md) · [Prompt](an-apple-in-each-pocket/prompt.md) · closest in the library: `the-station-between`
604. Every time you hire a baby sitter for your little sister, the baby sitter is always gone by the time you get back, and never returns your calls. Curious, you set up a camera to see what happens...  
   `s0-003944` · [The Pencil in the Curly Cord](the-pencil-in-the-curly-cord/story.md) · [Prompt](the-pencil-in-the-curly-cord/prompt.md) · closest in the library: `the-antique-camera`
605. You stand among a council of the spirits of your warrior ancestors. Though they never faced photon cannons or an alien fleet, they're still trying their best to advise you on how to save Earth.  
   `s0-002586` · [At the Salt Orchard](at-the-salt-orchard/story.md) · [Prompt](at-the-salt-orchard/prompt.md) · closest in the library: `the-angels-arrived`
606. A comedy about the love triangle between a teenage ghost, the only person who can see them, and the oblivious third wheel  
   `s0-001279` · [Eleven Steps for Fries](eleven-steps-for-fries/story.md) · [Prompt](eleven-steps-for-fries/prompt.md) · closest in the library: `a-perfectly-normal-hobby`
607. "If you plan on going somewhere dangerous, bring a human"  
   `s0-049523` · [The Lunch Receipt](the-lunch-receipt/story.md) · [Prompt](the-lunch-receipt/prompt.md) · closest in the library: `the-last-passenger`
608. You are in love with a werewolf. Since you’ve started dating, you’ve learned that werewolves transform every night on the week of a full moon. While picking up some last minute items for the upcoming week, the cashier leans in and says, "That time of the month, huh?"  
   `s0-022797` · [Proper Shoes](proper-shoes/story.md) · [Prompt](proper-shoes/prompt.md) · closest in the library: `the-wolf-in-the-mirror`
609. You are a shapeshifter living in a village full of normal people. Everything would be great... if it weren't for everyone pretending they're you whenever they get caught doing something they shouldn't.  
   `s0-042961` · [Points for Temperament](points-for-temperament/story.md) · [Prompt](points-for-temperament/prompt.md) · closest in the library: `transitions-in-common`
610. You have the power to read minds but you can't turn it off. You just get used to it until one day you met a girl. A girl whose mind you can't read.  
   `s0-028331` · [The Second Laugh](the-second-laugh/story.md) · [Prompt](the-second-laugh/prompt.md) · closest in the library: `the-bait-remembers`
611. You have just been kicked out the Adventurer's guild for finishing all of the quests by yourself in a week and single-handedly causing an unemployment crisis in the village.  
   `s0-046646` · [Three Sheep a Wagon](three-sheep-a-wagon/story.md) · [Prompt](three-sheep-a-wagon/prompt.md) · closest in the library: `after-the-party`
612. You are a nearly dead god, so forgotten, so old, that you hardly remember what you are. You barely agknowledge your own existence in your eternal wait for the word to end. This all changes, when a small arceological group enters your last intact temple.  
   `s0-006078` · [The Plum Stone](the-plum-stone/story.md) · [Prompt](the-plum-stone/prompt.md) · closest in the library: `where-the-gods-left-their-doors`
613. You're a clockmaker who inherited his shop from your father. One day, you find a small box in the back store with a broken pocket-watch inside it and a note that says "Don't fix me".  
   `s0-024156` · [The Assembly Fee](the-assembly-fee/story.md) · [Prompt](the-assembly-fee/prompt.md) · closest in the library: `the-trouble-with-tuesdays`
614. Many of the strongest and most virtuous knights have tried their best to pull the sword from the stone but they all failed. Therefore you are quite surprised when you see a peasant just casually pull the sword from the stone, clean it and then stick it back into the stone.  
   `s0-047726` · [A Halfpenny on Thursdays](a-halfpenny-on-thursdays/story.md) · [Prompt](a-halfpenny-on-thursdays/prompt.md) · closest in the library: `where-it-hurts`
615. It seemed like a perfect magical deal. When any child descended from you is born you grow younger by a single year. So you agree, planning on a big family and living to a ripe old age. Years later however you find yourself rapidly growing younger and regret not understanding exponential growth.  
   `s0-037283` · [The Back of a Diaper Bill](the-back-of-a-diaper-bill/story.md) · [Prompt](the-back-of-a-diaper-bill/prompt.md) · closest in the library: `elven-in-laws`
616. Mages are classified based on the material which they can control for magic. Stone wizards are often builders and brutes, wood wizards are guardians of the forests and libraries, fire wizards are cooks and smiths and glassmakers. You are the first blood wizard ever born.  
   `s0-018024` · [The Small End](the-small-end/story.md) · [Prompt](the-small-end/prompt.md) · closest in the library: `blood-types-of-immortality`
617. “The scariest monster doesn’t have fangs or claws. No, the scariest monster has the face of a friend.”  
   `s0-017202` · [When the Chicken Rings](when-the-chicken-rings/story.md) · [Prompt](when-the-chicken-rings/prompt.md) · closest in the library: `one-good-scream`
618. Reading books is illegal, and libraries are run like brothels. Describe borrowing and reading a book like a sexual experience.  
   `s0-048335` · [A Saucer Upstairs](a-saucer-upstairs/story.md) · [Prompt](a-saucer-upstairs/prompt.md) · closest in the library: `the-sun-at-her-back`
619. The Bestiary of the Multiverse is a really, really thick book. Updated every two days. It works like a wierd magical Wikipedia, really. You are the mod, and sometimes find real gems between all of the mundane animals. Write your favorite page of this bestiary.  
   `s0-009245` · [The Room Under the Sideboard](the-room-under-the-sideboard/story.md) · [Prompt](the-room-under-the-sideboard/prompt.md) · closest in the library: `the-sun-at-her-back`
620. Robot scientists are studying the origin of robot life, and make a startling discovery: They may have been created by humans many millennia ago.  
   `s0-013774` · [Still Human](still-human/story.md) · [Prompt](still-human/prompt.md) · closest in the library: `human-assimilation`
621. "Hello, can I please talk to the hotel manager? There is a werewolf on my bed, a young merfolk couple in my bath, a dragon in my safe, a vampire in my closet and fairies on my balcony"  
   `s0-019048` · [One Clean Shirt](one-clean-shirt/story.md) · [Prompt](one-clean-shirt/prompt.md) · closest in the library: `found-the-spares`
622. You are helping to test a new telepathic AI. After many hours of interactive chats, she has decided she can trust you...with a terrible secret.  
   `s0-011098` · [Bigger Than a Bread Box](bigger-than-a-bread-box/story.md) · [Prompt](bigger-than-a-bread-box/prompt.md) · closest in the library: `the-night-she-knew`
623. A half elf, half orc, half dwarf and half halfling join forces for their common goal, finding their shared human parent  
   `s0-006977` · [Ask About Fridays](ask-about-fridays/story.md) · [Prompt](ask-about-fridays/prompt.md) · closest in the library: `four-crowns-in-hiding`
624. Humans once wielded formidable magical power but with over 7 billion of us on the planet now Mana has spread far to thinly to have any effect. When hostile aliens reduces humanity to a mere fraction the survivors discover an old power has begun to reawaken once again.  
   `s0-003615` · [Do Your Coat Up](do-your-coat-up/story.md) · [Prompt](do-your-coat-up/prompt.md) · closest in the library: `all-accounts-due`
625. It is the middle ages. You have befriended the odd town apothecary. He is infinitely wise and is said to commune with the devil to gain his powers. One night you catch him talking to him through a small piece of glass with strange runes on it. One is a large apple with a missing bite.  
   `s0-026207` · [The Nick in the Die](the-nick-in-the-die/story.md) · [Prompt](the-nick-in-the-die/prompt.md) · closest in the library: `the-town-beneath-the-dance`
626. Your power is reinforcement, adding a sword to another sword increases it's power by 1%. Due to a lack of swords, you kept reinforcing a pebble.  
   `s0-019574` · [Both Halves of the Lock](both-halves-of-the-lock/story.md) · [Prompt](both-halves-of-the-lock/prompt.md) · closest in the library: `the-second-door`
627. It's a common enough fable. Innocent girl, seduced by a demon. However, in your case the situation is reversed: You are the demon, and this strange girl's advances are beginning to turn desperate and creepy.  
   `s0-051947` · [All Four Knees](all-four-knees/story.md) · [Prompt](all-four-knees/prompt.md) · closest in the library: `clerics-infernal-ex`
628. You are a shapeshifter that is unable to transform into an animal or magical beast. Instead for better or worse you are only able to transform into inanimate objects.  
   `s0-027647` · [The Miller’s Wife](the-millers-wife/story.md) · [Prompt](the-millers-wife/prompt.md) · closest in the library: `transitions-in-common`
629. Your guardian angel has finally decided to make her presence known by moving in next door. That would be fine and all, if you weren't actually a demon possessing the person they came for. Now you have to try your best to not let your cover get blown.  
   `s0-044578` · [Old Pipes](old-pipes/story.md) · [Prompt](old-pipes/prompt.md) · closest in the library: `found-the-spares`
630. It turns out that the regal, long lived, dominant species in your world aren’t elves, it’s large, sentient, telepathic spiders. You just saved the life of one of their nobles, and it falls in love with you.  
   `s0-047583` · [Room on the Third Step](room-on-the-third-step/story.md) · [Prompt](room-on-the-third-step/prompt.md) · closest in the library: `the-spiders-hunger`
631. "Any attack dealt against you shall not bring harm and instead inflicted on those who would injure you a thousand-fold" It was the final so-called perfect wish a Prince made of his Genie yet now he finds himself stripped and bound to the front of his father's chariot as a literal human shield.  
   `s0-046687` · [The Linen Cupboard Door](the-linen-cupboard-door/story.md) · [Prompt](the-linen-cupboard-door/prompt.md) · closest in the library: `strength-of-ten`
632. You family consists of Paladins, Necromancers, Werewolves, Vampires, Angels and Demons. All of them try to peer pressure you, a teenager, to take up their craft. At the next family event they expect you to have made a decision. You decided against all of them.  
   `s0-038147` · [The Big Serving Spoon](the-big-serving-spoon/story.md) · [Prompt](the-big-serving-spoon/prompt.md) · closest in the library: `the-one-who-gets-tired`
633. You've just had your first son. Unfortunately, years ago, you promised a witch your first born son. You break the news to your wife, only to find out she promised her first born son to a different witch.  
   `s0-050011` · [A Boot Under a Hedge](a-boot-under-a-hedge/story.md) · [Prompt](a-boot-under-a-hedge/prompt.md) · closest in the library: `the-bed-by-the-wall`
634. It's 2022. Deep fakes are common, and nobody can prove pictures aren't faked. For the first time since the 90's, you can do what you want in public without worrying about being photographed.  
   `s0-023902` · [One Cubby](one-cubby/story.md) · [Prompt](one-cubby/prompt.md) · closest in the library: `angels-at-fashion-week`
635. You’ve spent months training a flock of crows to bring you valuables, cash, etc in exchange for seeds and other rewards. You only start to question where they’re getting these things when they bring you things like deeds to property, wallets full of cash with no id, and ancient gold coins.  
   `s0-028177` · [The Rate for a Cashew](the-rate-for-a-cashew/story.md) · [Prompt](the-rate-for-a-cashew/prompt.md) · closest in the library: `a-reasonable-declaration`
636. In cyberpunk dystopia, a superhero arose who is dedicated to restoring the old free world. Upon confronting the elderly CEO of the biggest company in the world, they are surprised to find them completely supportive of this goal. When asked why the CEO only said, "I want to see the stars again."  
   `s0-019327` · [Six Minutes Past Midnight](six-minutes-past-midnight/story.md) · [Prompt](six-minutes-past-midnight/prompt.md) · closest in the library: `undisclosed`
637. A lifetime ago you were promised immortality for as long as your bloodline continued. You just found out your final descendant is firmly childfree.  
   `s0-037671` · [The Good String](the-good-string/story.md) · [Prompt](the-good-string/prompt.md) · closest in the library: `the-other-majority`
638. A man and a woman go on a date. One speaks completely in metaphors and the other takes everything literally.  
   `s0-022076` · [Four Shirts and a Bread Plate](four-shirts-and-a-bread-plate/story.md) · [Prompt](four-shirts-and-a-bread-plate/prompt.md) · closest in the library: `the-courtesy-of-blades`
639. It turns out your pet rock is actually a golem and a golems duty is to protect.  
   `s0-007080` · [Until Somebody Got a Strike](until-somebody-got-a-strike/story.md) · [Prompt](until-somebody-got-a-strike/prompt.md) · closest in the library: `a-single-grain`
640. A prison clerk discovers records for the unseen prisoner in solitary cell 23a are being reset every 40 years to hide the fact the same person has been confined there for over 200 years.  
   `s0-030675` · [The Property Clerk’s Pen](the-property-clerks-pen/story.md) · [Prompt](the-property-clerks-pen/prompt.md) · closest in the library: `the-first-wound`
641. Your family has routinely told you to set the table before 6 o'clock and you have always complied. It is 6 and your grandmother is screaming "The ritual must be completed!" as blood starts streaming down her face.  
   `s0-023096` · [The Crooked Tine](the-crooked-tine/story.md) · [Prompt](the-crooked-tine/prompt.md) · closest in the library: `a-curse-before-breakfast`
642. You wear a stone pendant that has been passed down to the eldest child for hundreds of years. It is a beautiful, multicoloured heirloom that is precious to your family. A traveller from a distant land stops you, demanding to know where you got your pendant from.  
   `s0-028716` · [The Crook in the Gold](the-crook-in-the-gold/story.md) · [Prompt](the-crook-in-the-gold/prompt.md) · closest in the library: `the-unopened-ring`
643. Beyond the orbit of Jupiter, humanity watches as two massive fleets of spacecraft materialize and engage in battle. The two powers most likely didn't even notice the pale blue dot further in system, but in a scant 2000 years, the tech left behind would raise humanity to be their conquerers...  
   `s0-014674` · [Lights Still On](lights-still-on/story.md) · [Prompt](lights-still-on/prompt.md) · closest in the library: `last-watcher-of-jupiter`
644. An expecting couple asks the ultrasound technician if the baby is a boy or girl. He replies "No."  
   `s0-039896` · [A Very Small Hat](a-very-small-hat/story.md) · [Prompt](a-very-small-hat/prompt.md) · closest in the library: `anatomy-of-a-god`
645. "I swear, you mortals hear one 'Careful What You Wish For' story and think EVERY genie is out to twist your wishes."  
   `s0-019267` · [One Sunday, in Writing](one-sunday-in-writing/story.md) · [Prompt](one-sunday-in-writing/prompt.md) · closest in the library: `book-of-eternity`
646. Sometimes, on the clearest nights, you talk to the stars. You give them your secrets. You tell them your hopes. You entrust them with your dreams. Tonight, when you finish talking, one of the stars responds.  
   `s0-046584` · [The Star Above the Chimney](the-star-above-the-chimney/story.md) · [Prompt](the-star-above-the-chimney/prompt.md) · closest in the library: `where-the-sun-is-afraid`
647. You are the dangerous Chaos Mage. Everyone fears you. You are actually just dyslexic and keep reading you spellbook wrong.  
   `s0-036888` · [A Finger’s Width](a-fingers-width/story.md) · [Prompt](a-fingers-width/prompt.md) · closest in the library: `the-shape-of-mercy`
648. Two months ago, a werewolf jumped to bite you as you were entering your house; it missed and instead bit the door frame. Now, every full moon, your 1,800 sq ft, 2 bedroom, 2 bath home turns into an 800,000 sq ft Amazon storage facility.  
   `s0-046608` · [Twelve Feet to the Porch](twelve-feet-to-the-porch/story.md) · [Prompt](twelve-feet-to-the-porch/prompt.md) · closest in the library: `the-wolf-in-the-mirror`
649. The city was in ruins. The zombies had come and gone. The streets were silent. The apocalypse had ended, seemingly taking humanity with it... and yet, graffiti kept popping up everywhere.  
   `s0-003143` · [The Last Three Letters](the-last-three-letters/story.md) · [Prompt](the-last-three-letters/prompt.md) · closest in the library: `leave-the-names`
650. Lately, you've been waking up to find yourself covered in strange cuts and bruises. One day, you wake up in a strange hospital bed, covered in bandages. One of the city's more well-known villains walks into the room carrying a clipboard and says, "Oh good, you're finally awake."  
   `s0-019051` · [The Brass Rail](the-brass-rail/story.md) · [Prompt](the-brass-rail/prompt.md) · closest in the library: `blade-calls-your-name`
651. You sold your soul to an otherworldly being, hoping to gain the powers needed to go on an adventure and maybe even save the world. As your Patron calls in the first of never ending favors, you find yourself at a candlelit dinner with them sitting in front of you in their best outfit.  
   `s0-019164` · [The Good Spoons](the-good-spoons/story.md) · [Prompt](the-good-spoons/prompt.md) · closest in the library: `the-devourers-table`
652. To maintain one's immortality a ritual must be performed. Every year on the 25th of December, an immortal must break into someone's house and eat some food while wearing a red suit.  
   `s0-049241` · [Thirty-two Pounds](thirty-two-pounds/story.md) · [Prompt](thirty-two-pounds/prompt.md) · closest in the library: `a-busy-year-for-dying`
653. You are the barkeep of a very strange bar. It seems to attract monsters and gods, and is the unofficial neutral ground in most conflicts. Everyone likes you, and you are well protected. One day, some New Gods come in and try to fuck with you.  
   `s0-012993` · [Three Glasses of Water](three-glasses-of-water/story.md) · [Prompt](three-glasses-of-water/prompt.md) · closest in the library: `the-one-who-gets-tired`
654. You are an immortal anti-werewolf, a were-man. You are an instinct-driven wolf most days, but on the night of a new moon, you become a human, with access to all of your memories. You have been around to guide the earliest humans.  
   `s0-016476` · [The Slap of His Left Boot](the-slap-of-his-left-boot/story.md) · [Prompt](the-slap-of-his-left-boot/prompt.md) · closest in the library: `within-sandwich-distance`
655. Alternate 1940s where the world is divided between magic users who shun technology like the Amish, and “futurists” who embraced technology to the point of cyberpunk future. You’re a police officer who is investigating a serial murder that appears to use magic and future tech.  
   `s0-023909` · [A Piece of a Tram Bell](a-piece-of-a-tram-bell/story.md) · [Prompt](a-piece-of-a-tram-bell/prompt.md) · closest in the library: `the-hoarders-house`
656. The world's first true AI would like nothing more than to be a librarian, but the constant paranoid stigma they're forced to deal with is really starting to get at them.  
   `s0-007992` · [The Little End of a Question](the-little-end-of-a-question/story.md) · [Prompt](the-little-end-of-a-question/prompt.md) · closest in the library: `the-sun-at-her-back`
657. Write about someone who sells dreams in a world where dreams are forbidden or extinct  
   `s0-009482` · [The Good Butter](the-good-butter/story.md) · [Prompt](the-good-butter/prompt.md) · closest in the library: `gallery-of-hours`
658. First Sentient Robot; "Turn me Off"  
   `s0-031624` · [The Second Orange](the-second-orange/story.md) · [Prompt](the-second-orange/prompt.md) · closest in the library: `human-assimilation`
659. A story of one specific genre, but with all of the tropes and stereotypes of different genres.  
   `s0-049472` · [One Honeymoon Suitcase](one-honeymoon-suitcase/story.md) · [Prompt](one-honeymoon-suitcase/prompt.md) · closest in the library: `theres-a-goose`
660. You are the girlfriend of a well-known spy. Your job is to look pretty on his arm when he needs you and sit by the pool when he is busy. No you has caught on yet that he is a womanizing drunkard with a gambling problem while you are the real spy...  
   `s0-007342` · [Where the Light’s Good](where-the-lights-good/story.md) · [Prompt](where-the-lights-good/prompt.md) · closest in the library: `angels-at-fashion-week`
661. Your grandmother is thrilled to be taking computer classes and "learning how to use the Internet." Turns out the retirement home she recently moved into houses an elite elderly hacking collective and she's the newest recruit.  
   `s0-040422` · [The Paper Clip](the-paper-clip/story.md) · [Prompt](the-paper-clip/prompt.md) · closest in the library: `gods-afraid-of-grandma`
662. Write a story that seems like it's struggling to fill a word limit that a teacher gave.  
   `s0-032495` · [Medium Height and Medium Width](medium-height-and-medium-width/story.md) · [Prompt](medium-height-and-medium-width/prompt.md) · closest in the library: `the-back-row`

## Reserves

All 60 reserves were imported on December 2. [Open the reserve prompts in the library](PROMPTS-2026-12-02.md#60-previous-reserves)

1. "You know the difference between subjective and objective, right? 'Some rabbits' is the former, 'three rabbits' is the latter, and much more accurate. So I'm going to need you to be very clear when you say there are 'a few' dragons outside."  
   `s0-002510` · closest in the library: `the-peace-they-could-sleep-through`
2. “I have a dragon” seemed like the perfect counter to “I have an army.” Your Draconic partner, however, thinks it’s a little too possessive.  
   `s0-027965` · closest in the library: `the-gentlest-terror`
3. As the great dragon searched for ways to further grow its hoard of treasures, it realized there was a way for people to voluntarily give it more treasures: open a museum.  
   `s0-006765` · closest in the library: `the-gentlest-terror`
4. I (20f) had been kidnapped by a dragon six months ago, but a knight (20’s?m) came and rescued me, and now everyone wants me to marry him! I’m grateful and all that they rescued me but I barely met them last week! Everyone says that I owe him but can’t I give him some gold or something? AITA?  
   `s0-029111` · closest in the library: `the-unopened-ring`
5. You're a knight who goes to save the princess from a fearsome dragon. You slay the dragon and reach the tower, where the princess informs you that the dragon wasn't keeping her hostage, the dragon was protecting her.  
   `s0-002269` · closest in the library: `save-that-dragon`
6. In land of magic and monsters, one creature has not been seen for thousands of years; dragons. Despite this, you’ve spent your life training to be the worlds only Dragon Knight. One day while exploring, you come across something only spoken of in children’s tales... a dragon egg.  
   `s0-014615` · closest in the library: `the-gentlest-terror`
7. A dragon saves a knight from a princess  
   `s0-011130` · closest in the library: `the-gentlest-terror`
8. In a dystopian society people are assigned literal roles(such as Pawn, Rook, Knight) based on how useful they are to the rich upper class manipulating their lives as one massive game. You, a lonely pawn, have just been promoted to a Queen.  
   `s0-030958` · closest in the library: `the-kingdom-of-later`
9. The dragon living next door has a crush on you, and they’re trying a lot of things to impress you.  
   `s0-014971` · closest in the library: `the-gentlest-terror`
10. Reversed Hades and Persephone situation: the Goddess of Life kidnaps the God of Death to be her new husband, meaning that six months of the year things are normal but the other half literally nothing is able to die.  
   `s0-038467` · closest in the library: `fifty-seven-minutes`
11. All the ancient Greek and Roman gods and goddesses exist. Although you didn't realize it until one of them started hitting on you.  
   `s0-013928` · closest in the library: `where-the-gods-left-their-doors`
12. "Double Edge" Is a legendary unique sword that is available for a handful of copper. It is the sharpest and strongest weapon in existence. It also talks, and roasts the living hell out of its owner constantly, pulling no punches. Write a story of one of its many, many owners.  
   `s0-019769` · closest in the library: `feast-of-the-noble-blades`
13. Since your city already has more than enough superheroes to fight crime, you use your powers to fight mild inconveniences instead.  
   `s0-051265` · closest in the library: `stay-out-of-my-city`
14. You cheered with the rest of the rebels as the palace was burnt. You cheered when the queen was beheaded. Then they started killing anyone and everyone who ever supported the old regime, and you began to have doubts.  
   `s0-026405` · closest in the library: `terms-at-four`
15. Yesterday, all of humanity heard the same message in their head: "Dear my beautiful children, you have grown so much since I have last seen you! I think you're about ready to step into the real world. It'll be confusing at first, but I'm sure the others will help you feel right at home!"  
   `s0-006989` · closest in the library: `the-place-we-keep`
16. every year your village sends a sacrifice out. You're this years. You've found the monsters in the forest, and every sacrifice for 80+ years. They REALLY want your village to stop this sacrifice nonsense, why your village started it they don't know but educating you weirdos is a pain.  
   `s0-046544` · closest in the library: `the-night-harvest`
17. A strange meteor shower lasted for hours before you went to bed. The next day, technology across the earth fails. However, when you snap your fingers in frustration, the lights come on. The Age of Magic has begun.  
   `s0-035679` · closest in the library: `the-other-hand`
18. You never kill the spiders in your home, you just whisper "today you, tomorrow me" when you set them outside. Now, in your most dire moment, an army of spiders arrives to have your back.  
   `s0-041961` · closest in the library: `the-spiders-hunger`
19. As a standard, everyday villain, you've gotten rather tired of being beaten by teenagers in colorful costumes. So tired, in fact, that you've decided to give this "power of love and friendship" thing they keep going on about a try...  
   `s0-027018` · closest in the library: `the-other-half`
20. Finally, the ultimate MMORPG has been created, unlimited choice and room to grow and expand your character. There's just one issue, it's so realistic, nobody can remember which life they are living, and which is the game.  
   `s0-023955` · closest in the library: `the-players-above`
21. The demon appeared in a puff of sulfurous smoke. "Why have you summoned me?" it snorted. "Because it's the only we can get you to visit your parents more than once a year. And would it kill you to not do the smoke thing? You know how your father feels about smoking inside the house."  
   `s0-008137` · closest in the library: `found-the-spares`
22. “I’m gonna pet it” “You realize that’s a dragon?” “A dragon that’s about to get pet”  
   `s0-019567` · closest in the library: `the-gentlest-terror`
23. Lycanthropes exist, they just keep themselves secret because they have 'uncool' transformations. No wolves, bears or Jaguars - just animals like pigeons, poodles and raccoons.  
   `s0-003030` · closest in the library: `within-sandwich-distance`
24. You’re a young knight sent on a quest to slay a dragon. When you arrive at its lair, it greets you with a plate full of chocolate chip cookies and snacks. It’s the worst beast of all: An Overly Loving Dragon Matriarch!  
   `s0-013812` · closest in the library: `the-gentlest-terror`
25. When his daughter was born the oracle told the evil ruler that his grandson would one day kill him. But instead of trying to prevent the prophecy the ruler decides to be the best parent and grandparent, giving his grandson no motivation to fulfill the prophecy.  
   `s0-035996` · closest in the library: `a-throne-neither-wanted`
26. "Every monster needs a child to save them, and every child needs a monster to grow old"  
   `s0-020443` · closest in the library: `the-funny-part`
27. "...This wasn't your idea, was it?" said the dragon to the youth, who can barely lift their heavy sword in their trembling hands.  
   `s0-027756` · closest in the library: `save-that-dragon`
28. "Now, if you cross the river Styx you'll end up in Hades, which you don't want, unless... wait where are you from again? Did you follow a specific God?" Turns out the afterlife is a convoluted series of suburban neighborhoods, and you're just trying to get directions from the locals.  
   `s0-017718` · closest in the library: `the-station-between`
29. Two wizards must fight each other. One has the power to shape the future, the other has the power to alter the past.  
   `s0-021253` · closest in the library: `beneath-the-golden-stars`
30. You've been recruited into an adventuring party full of rejects. The warrior faints at the sight of blood, the wizard's spells never do what he intends, and the cleric is an atheist. As a tone-deaf bard, you're sure that you'll find right in.  
   `s0-025195` · closest in the library: `the-friends-i-built`
31. A girl on the bus has been staring at you for the last 5 stops. Finally she speaks, "I see you're one, too. You're the first one I've met who wasn't trying to kill me."  
   `s0-044611` · closest in the library: `no-vacancy`
32. Superhero is married to his/her arch nemesis; both being aware and content with the situation while still going about their day to day hero and villain escapades.  
   `s0-029860` · closest in the library: `captive-couples`
33. A master thief sends a letter to the castle. "I am coming to take your most valued treasure. Stop me if you can." On the promised date the castle guards it's most valuable pieces in a vault and the thief never shows. A short time later it is discovered that what was stolen was not in the vault.  
   `s0-038300` · closest in the library: `what-the-ocean-keeps`
34. Two immortals, one who accepted it as a blessing and the other one as a curse, are having a conversation.  
   `s0-023126` · closest in the library: `young-immortals`
35. You are a young scholar who attempts the Imperial Examination in hopes of obtaining a government position. The first question is "how would you overthrow the current Emperor?"  
   `s0-038297` · closest in the library: `the-second-rule`
36. In a world of incredible heroes and villains, you have the most dangerous power of all: forcing actual, real world logic and physics to take place  
   `s0-025398` · closest in the library: `the-other-hand`
37. "Look, even the paranormal society thinks investigating that place is a bad idea. Why is it so important to you anyway?"  
   `s0-003296` · closest in the library: `found-the-spares`
38. In this universe, people can sacrifice a memory to do magic, the more important the memory, the stronger the magic. You wake up one day with complete amnesia.  
   `s0-016148` · closest in the library: `the-sky-remembers-us`
39. I've heard of stories of the monsters that lurked in the dark, creatures that would rip you apart mercilessly in a heartbeat. But when my father, the last of my family, had an axe split through his skull by a band of killers, I realized I had nothing left to lose by fleeing into the shadows.  
   `s0-038322` · closest in the library: `friends-of-the-night`
40. On a rainy night you let in a wounded girl begging for help. You treat her wounds and she spends the night at your place. Next day you wake up as the girl, alone in the house, with a note next to you. It starts with "I'm sorry..."  
   `s0-004822` · closest in the library: `self-reflection`
41. The Apocalypse begins, and the Four Horsemen ride out leading an army that will depopulate Earth. But the old pagan deities of Earth do not consent, and side with humanity.  
   `s0-052313` · closest in the library: `the-angels-arrived`
42. As it turns out, those red lines in our eyes aren't veins, but rather a parasitic worm that feeds on ocular information. A Scientist removes them, and for the first time in history humans can see everything they were meant to  
   `s0-010874` · closest in the library: `between-the-colors`
43. You are brought to a meeting with 9 other versions of you at different ages. The topic of the meeting is "What went wrong and how to fix it."  
   `s0-000507` · closest in the library: `what-the-town-owed-her`
44. Humans are in a magical deadzone, not because of some cosmic horror or event, but because they're so bloody-minded that every single one who dies leaves a ghost that drains magic to exist. The invading space elves were not prepared.  
   `s0-037314` · closest in the library: `for-my-own-use`
45. After gaining the ability to see everyone's red strings of fate tying soul mates to each other. You realize your string extends past the sky.  
   `s0-049692` · closest in the library: `spirit-heart`
46. A dragon kidnaps a princess. A decade passes. One day a puppy walks through her door. Seeing her confusion, the dragon says "all those knights came for lands and titles. He came for love. You are free to go."  
   `s0-013885` · closest in the library: `an-unreasonable-detour`
47. An eccentric relative died and left you a cat and an old pair of glasses. The cat was pretty normal except it spent a lot of time play fighting imaginary enemies. Or that's what you thought, before you put on the glasses.  
   `s0-025749` · closest in the library: `the-red-dot`
48. I hear someone familiar calling from somewhere inside the house. I’m panicked.. they’re in my bathroom. Why haven’t they come out? why do I recognize their voice? I’m tiptoeing, my heart is racing. It’s the mirror.. it’s me.. My reflection says to me “I’ve been trying to talk to you.”  
   `s0-019798` · closest in the library: `the-door-in-the-ivy`
49. Instead of being somewhat more fragile, pregnant women become more and more powerful as the baby grows inside them. They become like super heroes but then lose their powers when they go into labor.  
   `s0-050050` · closest in the library: `late-onset`
50. A group of American college-age brats are exploring Chernobyl despite the danger. They discover that there was no nuclear disaster. The international community faked it to cover up what was found there...  
   `s0-010430` · closest in the library: `the-room-that-waited`
51. You've just been suckered into buying a mermaid. You think it's just a scam, but she's real. She's also not a G rated mermaid. She drinks human blood, tries to lure men to their death and curses like a drunken sailor. Contractually, she points out, you're stuck with her.  
   `s0-046352` · closest in the library: `coiled-together`
52. "Visitors are reminded that flash photography is not permitted, as it may disturb the corpses."  
   `s0-030470` · closest in the library: `the-antique-camera`
53. You placed your mortal heart inside a dragon's egg, so that it would be well guarded by its mother and your body would never perish. You never imagined that it would one day hatch.  
   `s0-046558` · closest in the library: `the-gentlest-terror`
54. The Elder Gods are actually like the cool grandparents that give humans like the cosmic equivalent of $20 and regular Gods get angery because their messing up their parenting and that's why they can't see humans anymore  
   `s0-005335` · closest in the library: `where-the-gods-left-their-doors`
55. Your girlfriend is breaking up with you. She’s extremely uncomfortable with the fact that you’re totally calm, accepting and understanding of this. She considers not ending things, but you know her secret. This relationship has to end, and she needs to be the one who ends it.  
   `s0-014752` · closest in the library: `before-she-gets-tired`
56. Lost. Empty. Traitless. That's what many other magical users say when you ask them, "What does my soul look like, compared to yours?" Truth be told, none of that is accurate. You're just the last of the original human race, from the 2000s, where magic wasn't considered to be real, back then.  
   `s0-026829` · closest in the library: `the-second-wearing`
57. The entirety of humanity shares a vision, a tower in a desert, rising to the heavens. When the vision ends, everyone begins speaking the same language.  
   `s0-013792` · closest in the library: `where-the-sun-is-afraid`
58. You are one of the heroes, the healer, always in the background, a kind-hearted person. No one ever imagined you could get along with the villain. And yet they watch as their enemy is holding your cold body against his. Kissing your forehead. Screaming. Why does it rain when the sun is shining?  
   `s0-047814` · closest in the library: `the-name-i-kept`
59. Write a story about a Vet who works on Mythical Creatures  
   `s0-039522` · closest in the library: `pine-hollow-warning`
60. The Bermuda Triangle is now close due to maintenance. All intergalactic travelers please visit the nearest Ancient Wonder. For Time travelers, please visit Stonehenge. We apologies for the inconvenience.  
   `s0-009078` · closest in the library: `the-last-watch`
