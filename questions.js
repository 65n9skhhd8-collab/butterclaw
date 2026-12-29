// Daily questions, five per day in this order. Day 1 is 2026-12-28.
// Only add to the end: changing the order changes what people already played.
// q question, a answer, f short fact, p optional prefix such as "$"
const QUESTIONS = [
{q:"How many dots are on a pair of dice?",a:42,f:"21 on each die."},
{q:"How many bones are in an adult human body?",a:206,f:"Babies start with more. Some fuse as they grow."},
{q:"How many parishes does Louisiana have?",a:64,f:"Most states call them counties."},
{q:"How many feet tall is the Statue of Liberty, from the ground to the torch?",a:305,f:"About half of that is the pedestal and foundation."},
{q:"How many minutes are in a week?",a:10080,f:"You spent some of them on this."},

{q:"How many keys are on a full-size piano?",a:88,f:"52 white and 36 black."},
{q:"How many gifts do you get in total in \"The Twelve Days of Christmas\"?",a:364,f:"One short of a full year of gifts."},
{q:"How many pounds of moon rock and soil did the Apollo missions bring back?",a:842,f:"From six landings."},
{q:"How many countries are in the United Nations?",a:193,f:"South Sudan was the latest to join, in 2011."},
{q:"How many feet are in a mile?",a:5280,f:"A mile is eight furlongs. Nobody knows why you'd ask."},

{q:"How many squares of any size are on a chessboard?",a:204,f:"64 small ones, plus all the bigger ones."},
{q:"How many days before Easter is Mardi Gras?",a:47,f:"40 days of Lent, plus Sundays, plus one last party."},
{q:"How many elements are on the periodic table?",a:118,f:"Number 118 is oganesson."},
{q:"How many feet long was the Titanic?",a:882,f:"And nine inches."},
{q:"How many islands are in the Philippines?",a:7641,f:"A new survey added more than 500 to the old count."},

{q:"How many times do a clock's hands overlap in one day?",a:22,f:"Not 24. It takes a bit over an hour each time."},
{q:"How many teaspoons are in a gallon?",a:768,f:"Please use a measuring cup."},
{q:"How many Pokémon were in the original games, counting Mew?",a:151,f:"Mew was number 151 and hidden."},
{q:"How many feet tall is the Gateway Arch in St. Louis?",a:630,f:"It's exactly as wide as it is tall."},
{q:"How many Earth days does it take Mars to go around the Sun?",a:687,f:"Your birthday would come about half as often."},

{q:"How many letters are in \"supercalifragilisticexpialidocious\"?",a:34,f:"You counted on your fingers. It's fine."},
{q:"How many bones are in one human hand, wrist included?",a:27,f:"Your two hands hold over a quarter of your bones."},
{q:"How many counties does Texas have?",a:254,f:"The most of any state."},
{q:"How many feet high is Mount Everest?",a:29032,f:"China and Nepal agreed on that number in 2020."},
{q:"How many seconds long is the first video ever posted on YouTube?",a:19,f:"\"Me at the zoo,\" from 2005."},

{q:"How many points is a perfect game of bowling?",a:300,f:"Twelve strikes in a row."},
{q:"How many dots does Pac-Man eat to clear a maze, counting the four big ones?",a:244,f:"240 small and four big."},
{q:"How many miles long is the Grand Canyon?",a:277,f:"Measured along the river."},
{q:"How many hours are in a year of 365 days?",a:8760,f:"You sleep through about a third of them."},
{q:"How many dollars did the U.S. pay for the Louisiana Purchase?",a:15000000,p:"$",f:"That's about three cents an acre."},

{q:"How many stickers are on a brand-new classic Rubik's Cube?",a:54,f:"Nine on each side. Peeling them is cheating."},
{q:"How many years did the Hundred Years' War last?",a:116,f:"1337 to 1453. Bad name."},
{q:"How many double stitches are on a Major League baseball?",a:108,f:"All sewn by hand."},
{q:"How many feet deep is Crater Lake, the deepest lake in the U.S.?",a:1943,f:"It fills a collapsed volcano in Oregon."},
{q:"How many U.S. electoral votes are there?",a:538,f:"270 wins."},

{q:"How many ridges are around the edge of a dime?",a:118,f:"A quarter has 119."},
{q:"How many chromosomes does a dog have?",a:78,f:"You have 46. Humbling."},
{q:"How many feet long is an NBA court?",a:94,f:"And 50 feet wide."},
{q:"How many inches are in a mile?",a:63360,f:"12 times 5,280."},
{q:"How many minutes did the first moonwalk last?",a:151,f:"Two hours and 31 minutes, on Apollo 11."},

{q:"How many tiles are in an English Scrabble set?",a:100,f:"Two of them are blank."},
{q:"How many feet long is the main span of the Golden Gate Bridge?",a:4200,f:"The longest in the world when it opened in 1937."},
{q:"If 20 people all shake hands with each other once, how many handshakes is that?",a:190,f:"20 times 19, divided by two."},
{q:"How many seconds are in a day?",a:86400,f:"24 times 60 times 60."},
{q:"How many Earths would fit side by side across the Sun?",a:109,f:"The Sun is about 865,000 miles wide."},

{q:"How many ribs do most people have?",a:24,f:"Twelve pairs, for men and women."},
{q:"How many feet below sea level is the lowest point in Death Valley?",a:282,f:"Badwater Basin."},
{q:"How many letters are in the longest word in major English dictionaries?",a:45,f:"It's a lung disease that starts with \"pneumono.\""},
{q:"How many dollars was the cheapest iPhone when it launched in 2007?",a:499,p:"$",f:"For four gigabytes."},
{q:"How many different five-card poker hands are possible?",a:2598960,f:"Only four of them are a royal flush."},

{q:"How many strings does a concert harp have?",a:47,f:"And seven pedals."},
{q:"How many cents do you have with one of each U.S. coin, penny through dollar?",a:191,f:"1, 5, 10, 25, 50 and 100."},
{q:"How many Earth days does Venus take to spin around once?",a:243,f:"Its day is longer than its year."},
{q:"How many feet tall is the Washington Monument?",a:555,f:"The world's tallest structure until the Eiffel Tower."},
{q:"How many characters could a tweet have at first?",a:140,f:"It doubled in 2017."},

{q:"What do all the numbers on a dartboard's edge add up to?",a:210,f:"1 through 20."},
{q:"How many square feet are in an acre?",a:43560,f:"A bit smaller than a football field."},
{q:"How many points are all the tiles in English Scrabble worth together?",a:187,f:"The Q and the Z are ten each."},
{q:"How many acres is Vatican City?",a:109,f:"The smallest country in the world."},
{q:"How many dollars did the U.S. pay Russia for Alaska?",a:7200000,p:"$",f:"About two cents an acre."},

{q:"How many bones are in one human foot?",a:26,f:"One fewer than your hand."},
{q:"How many games does each MLB team play in a regular season?",a:162,f:"Nearly twice as many as the NBA."},
{q:"How many meters tall is the Eiffel Tower, antennas included?",a:330,f:"It grows a few inches in summer heat."},
{q:"What do the numbers 1 through 100 add up to?",a:5050,f:"Fifty pairs that each make 101."},
{q:"How many miles around is the Earth at the equator?",a:24901,f:"It's slightly shorter around the poles."},

{q:"How many countries touch China by land?",a:14,f:"Tied with Russia for the most."},
{q:"How many members does the U.S. House of Representatives have?",a:435,f:"Voting ones, set by law since 1929."},
{q:"What's the highest score possible with three darts?",a:180,f:"Three triple twenties."},
{q:"How many feet tall is Denali, the highest mountain in North America?",a:20310,f:"It lost ten feet in a 2015 survey."},
{q:"What's the highest possible score in a perfect game of Pac-Man?",a:3333360,f:"First claimed in 1999."},
];
