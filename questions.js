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
{q:"How many points did Kobe Bryant score in his last NBA game?",a:60,f:"On 50 shots. Nobody told him to pass."},
{q:"How many players start the games in season one of Squid Game?",a:456,f:"The number on the main guy's tracksuit."},
{q:"How many feet are in a mile?",a:5280,f:"That's why Denver is the Mile High City. It's at 5,280 feet."},
{q:"How many countries are in the United Nations?",a:193,f:"South Sudan was the latest to join, in 2011."},

{q:"How many diamonds does it take to craft a full set of armor in Minecraft?",a:24,f:"Five, eight, seven and four."},
{q:"How many double stitches are on a Major League baseball?",a:108,f:"All sewn by hand."},
{q:"How many episodes of Breaking Bad are there?",a:62,f:"Element 62 is samarium. It treats cancer pain."},
{q:"How many days before Easter is Mardi Gras?",a:47,f:"40 days of Lent, plus Sundays, plus one last party."},
{q:"How many feet long was the Titanic?",a:882,f:"And nine inches."},

{q:"How many crayons are in Crayola's biggest classic box?",a:120,f:"The 64 box has the sharpener. That's the real flex."},
{q:"How many laps is the Daytona 500?",a:200,f:"Two and a half miles each."},
{q:"How many Pokémon were in the original games, counting Mew?",a:151,f:"Mew was number 151 and hidden."},
{q:"How many feet tall is the Gateway Arch in St. Louis?",a:630,f:"It's exactly as wide as it is tall."},
{q:"How many cents is Costco's famous hot dog and soda deal?",a:150,f:"The same price since the 1980s."},

{q:"How many letters are in \"supercalifragilisticexpialidocious\"?",a:34,f:"You counted on your fingers. It's fine."},
{q:"How many games does an NBA team play in a full regular season?",a:82,f:"Half of them at home."},
{q:"How many bones are in one human hand, wrist included?",a:27,f:"Your two hands hold over a quarter of your bones."},
{q:"How many counties does Texas have?",a:254,f:"The most of any state. Of course it is."},
{q:"How many feet high is Mount Everest?",a:29032,f:"China and Nepal agreed on that number in 2020."},

{q:"How many points is a perfect game of bowling?",a:300,f:"Twelve strikes in a row."},
{q:"How many gifts do you get in total in \"The Twelve Days of Christmas\"?",a:364,f:"One short of a full year of gifts."},
{q:"How many weeks was \"Old Town Road\" number one on the Hot 100?",a:19,f:"It broke a record in 2019."},
{q:"How many miles long is the Grand Canyon?",a:277,f:"Measured along the river."},
{q:"How many dollars did the U.S. pay for the Louisiana Purchase?",a:15000000,p:"$",f:"That's about three cents an acre."},

{q:"How many stickers are on a brand-new classic Rubik's Cube?",a:54,f:"Nine on each side. Peeling them is cheating."},
{q:"What's the most points Michael Jordan scored in one game?",a:69,f:"Against Cleveland, in 1990."},
{q:"How many flavors is Baskin-Robbins famous for?",a:31,f:"One for every day of the month."},
{q:"How many feet long is the main span of the Golden Gate Bridge?",a:4200,f:"The longest in the world when it opened in 1937."},
{q:"How many hours are in a year of 365 days?",a:8760,f:"You sleep through about a third of them."},

{q:"How many feet long is an NBA court?",a:94,f:"And 50 feet wide."},
{q:"How many episodes of Game of Thrones are there?",a:73,f:"People have opinions about the last six."},
{q:"How many seconds long is the first video ever posted on YouTube?",a:19,f:"\"Me at the zoo,\" from 2005."},
{q:"How many years did the Hundred Years' War last?",a:116,f:"1337 to 1453. Bad name."},
{q:"How many dollars was the cheapest iPhone when it launched in 2007?",a:499,p:"$",f:"For four gigabytes."},

{q:"How many tiles are in an English Scrabble set?",a:100,f:"Two of them are blank."},
{q:"How many home runs did Barry Bonds hit in 2001?",a:73,f:"Still the single-season record."},
{q:"How many varieties does the Heinz label brag about?",a:57,f:"They had more than 60 when they picked it."},
{q:"How many pounds of moon rock and soil did the Apollo missions bring back?",a:842,f:"From six landings."},
{q:"How many seconds are in a day?",a:86400,f:"24 times 60 times 60."},

{q:"How many ribs do most people have?",a:24,f:"Twelve pairs, for men and women."},
{q:"How many yards long is a football field, counting both end zones?",a:120,f:"Ten yards for each end zone."},
{q:"How many minutes long is Avengers: Endgame?",a:181,f:"Three hours and one minute. Go before it starts."},
{q:"How many feet below sea level is the lowest point in Death Valley?",a:282,f:"Badwater Basin."},
{q:"How many words are in Eminem's \"Rap God\"?",a:1560,f:"In about six minutes. It set a world record."},

{q:"How many players drop into a classic Fortnite battle royale match?",a:100,f:"99 of them are about to be annoyed."},
{q:"How many Olympic medals did Michael Phelps win?",a:28,f:"23 of them gold."},
{q:"How many characters could a tweet have at first?",a:140,f:"It doubled in 2017."},
{q:"How many feet tall is the Washington Monument?",a:555,f:"The world's tallest structure until the Eiffel Tower."},
{q:"How many cents do you have with one of each U.S. coin, penny through dollar?",a:191,f:"1, 5, 10, 25, 50 and 100."},

{q:"How many flavors does Dr Pepper say it's made of?",a:23,f:"They won't tell you which ones."},
{q:"How many games does each MLB team play in a regular season?",a:162,f:"Nearly twice as many as the NBA."},
{q:"How many dots does Pac-Man eat to clear a maze, counting the four big ones?",a:244,f:"240 small and four big."},
{q:"How many islands are in the Philippines?",a:7641,f:"A new survey added more than 500 to the old count."},
{q:"How many dollars did the U.S. pay Russia for Alaska?",a:7200000,p:"$",f:"About two cents an acre."},

{q:"How many episodes of Stranger Things are there?",a:42,f:"Across five seasons."},
{q:"What's the highest score possible with three darts?",a:180,f:"Three triple twenties."},
{q:"How many elements are on the periodic table?",a:118,f:"Number 118 is oganesson."},
{q:"How many meters tall is the Eiffel Tower, antennas included?",a:330,f:"It grows a few inches in summer heat."},
{q:"How many miles around is the Earth at the equator?",a:24901,f:"It's slightly shorter around the poles."},

{q:"How many dominoes are in a standard double-six set?",a:28,f:"Every pair of numbers, blank through six."},
{q:"How many home runs did Babe Ruth hit in his career?",a:714,f:"He started out as a pitcher."},
{q:"How many squares of any size are on a chessboard?",a:204,f:"64 small ones, plus all the bigger ones."},
{q:"How many feet tall is Denali, the highest mountain in North America?",a:20310,f:"It lost ten feet in a 2015 survey."},
{q:"What's the highest possible score in a perfect game of Pac-Man?",a:3333360,f:"First claimed in 1999."},
];
