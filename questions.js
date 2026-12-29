// Daily questions, five per day in this order. Day 1 is 2026-12-28.
// Four opinions, then one with a real answer. Only add to the end, five at a time.
// q question, k short name for the check, a the crawfish's number, f why, p prefix such as "$", real:1 for facts
const QUESTIONS = [
{q:"Out of 100, how good is cold pizza for breakfast?",k:"Cold pizza",a:88,f:"Better than it was last night."},
{q:"How many minutes late is officially rude?",k:"Being late",a:15,f:"Fourteen is traffic. Fifteen is a choice."},
{q:"Out of 100, how good is gas station sushi?",k:"Gas station sushi",a:12,f:"Twelve points for courage."},
{q:"How many dollars is too much for a burger?",k:"Burger money",a:19,p:"$",f:"At nineteen it had better sing."},
{q:"How many laps is the Daytona 500?",k:"Daytona laps",a:200,real:1,f:"Two and a half miles each."},

{q:"Out of 100, how good is ranch on pizza?",k:"Ranch on pizza",a:64,f:"He judges you. He also asks for some."},
{q:"How many minutes long is the perfect nap?",k:"Nap length",a:25,f:"Any longer and you wake up in another year."},
{q:"Out of 100, how good is a nap?",k:"Naps",a:96,f:"Four points off for the pillow lines on your face."},
{q:"How many people does it take to make it a party?",k:"A real party",a:14,f:"Thirteen is dinner with noise."},
{q:"How many episodes of Breaking Bad are there?",k:"Breaking Bad",a:62,real:1,f:"Element 62 is samarium. It treats cancer pain."},

{q:"Out of 100, how good is pineapple on pizza?",k:"Pineapple on pizza",a:55,f:"It's fine. Everyone needs to calm down."},
{q:"How many minutes before boarding should you be at the gate?",k:"Airport timing",a:45,f:"Your dad says 180. Your dad is wrong."},
{q:"Out of 100, how good is leftover gumbo?",k:"Leftover gumbo",a:97,f:"The second day is the real day."},
{q:"How many crawfish can one person eat before it gets impressive?",k:"Impressive eating",a:75,f:"He took this one personally."},
{q:"How many games does an NBA team play in a full regular season?",k:"NBA season",a:82,real:1,f:"Half of them at home."},

{q:"Out of 100, how good is a group project?",k:"Group projects",a:13,f:"One person did it. You know who."},
{q:"How many pairs of shoes is too many?",k:"Shoe limit",a:20,f:"You can only stand in one."},
{q:"Out of 100, how good is a pair of Crocs?",k:"Crocs",a:74,f:"Ugly. Correct."},
{q:"How many open browser tabs is too many?",k:"Browser tabs",a:23,f:"You're not going back to that article."},
{q:"How many cents is Costco's famous hot dog and soda deal?",k:"Costco hot dog",a:150,real:1,f:"The same price since the 1980s."},

{q:"Out of 100, how good is karaoke?",k:"Karaoke",a:62,f:"The mic is always in the wrong hands."},
{q:"How many dollars do you tip on a $60 dinner?",k:"The tip",a:12,p:"$",f:"Leave more if you moved the tables around."},
{q:"Out of 100, how good is an airplane window seat?",k:"The window seat",a:81,f:"Until you need the bathroom."},
{q:"How many minutes long can a movie be before it's too long?",k:"Movie length",a:150,f:"After that he wants an intermission and a snack."},
{q:"How many Olympic medals did Michael Phelps win?",k:"Phelps medals",a:28,real:1,f:"23 of them gold."},

{q:"Out of 100, how good is a surprise party?",k:"Surprise parties",a:38,f:"Fun for everyone but one person."},
{q:"How many minutes of snoozing is allowed?",k:"Snoozing",a:18,f:"Two snoozes. Then you're just late lying down."},
{q:"Out of 100, how good is chicken tenders at a nice restaurant?",k:"Fancy-place tenders",a:93,f:"The waiter respects it."},
{q:"How many vacation photos can you show someone?",k:"Vacation photos",a:25,f:"They stopped looking at nine."},
{q:"How many stickers are on a brand-new classic Rubik's Cube?",k:"Rubik's Cube",a:54,real:1,f:"Nine on each side. Peeling them is cheating."},

{q:"Out of 100, how good is decaf coffee?",k:"Decaf",a:22,f:"Warm brown water with a dream."},
{q:"What age is too old to go trick-or-treating?",k:"Trick-or-treating",a:16,f:"If you drove there, buy your own candy."},
{q:"Out of 100, how good is Waffle House at 2 a.m.?",k:"2 a.m. Waffle House",a:95,f:"Nobody has ever regretted it on the way in."},
{q:"What age should a kid get a phone?",k:"First phone",a:13,f:"Every kid in class already has one. Ask any kid."},
{q:"What's the most points Michael Jordan scored in one game?",k:"Jordan's best",a:69,real:1,f:"Against Cleveland, in 1990."},

{q:"Out of 100, how good is raisins in a cookie?",k:"Raisin cookies",a:25,f:"It isn't chocolate, and it knows."},
{q:"How many minutes should a shower take?",k:"Shower time",a:12,f:"Two for washing. Ten for winning old arguments."},
{q:"Out of 100, how good is parallel parking on the first try?",k:"First-try parking",a:99,f:"You looked around to see who saw."},
{q:"What temperature should the house be at night, in Fahrenheit?",k:"The thermostat",a:68,f:"Touch it and he'll know."},
{q:"How many minutes long is Avengers: Endgame?",k:"Endgame",a:181,real:1,f:"Three hours and one minute. Go before it starts."},

{q:"Out of 100, how good is candy corn?",k:"Candy corn",a:33,f:"He eats it every year and learns nothing."},
{q:"How many miles away does it count as a road trip?",k:"Road trip",a:150,f:"Before that, it's just a drive with snacks."},
{q:"Out of 100, how good is being in charge of the music in the car?",k:"Car DJ",a:85,f:"Fifteen points off for the pressure."},
{q:"What age is officially old?",k:"Old",a:62,f:"It goes up every year he has a birthday."},
{q:"How many players drop into a classic Fortnite battle royale match?",k:"Fortnite",a:100,real:1,f:"99 of them are about to be annoyed."},

{q:"Out of 100, how good is the middle seat?",k:"The middle seat",a:10,f:"You get both armrests. That's the law."},
{q:"How many dollars is a fancy bottle of wine?",k:"Fancy wine",a:40,p:"$",f:"Past that, nobody at the table can tell."},
{q:"Out of 100, how good is a mullet?",k:"Mullets",a:66,f:"Depends on the man. Mostly on the truck."},
{q:"How many guests is too many for a wedding?",k:"Wedding guests",a:175,f:"You don't know 175 people. Nobody does."},
{q:"How many episodes of Game of Thrones are there?",k:"Game of Thrones",a:73,real:1,f:"People have opinions about the last six."},

{q:"Out of 100, how good is a Monday?",k:"Mondays",a:15,f:"It means well."},
{q:"How many minutes should a haircut take?",k:"Haircuts",a:30,f:"Ten more if the barber has a story."},
{q:"Out of 100, how good is movie theater popcorn?",k:"Movie popcorn",a:90,f:"Gone before the movie starts."},
{q:"How many dollars would you pay to skip an hour-long line?",k:"Skipping the line",a:25,p:"$",f:"Double if there's a kid with you."},
{q:"How many crayons are in Crayola's biggest classic box?",k:"Crayola",a:120,real:1,f:"The 64 box has the sharpener. That's the real flex."},

{q:"Out of 100, how good is socks with sandals?",k:"Socks with sandals",a:41,f:"Comfort has a price, and people can see it."},
{q:"How many dollars would it take to eat a live cricket?",k:"Eating a cricket",a:100,p:"$",f:"He'd do it for less. He has."},
{q:"Out of 100, how good is a free T-shirt?",k:"Free T-shirts",a:70,f:"You'll never wear it. You'll never throw it out."},
{q:"How many days before Christmas can the tree go up?",k:"The tree",a:30,f:"Thanksgiving gets its turn first."},
{q:"How many counties does Texas have?",k:"Texas counties",a:254,real:1,f:"The most of any state. Of course it is."},

{q:"Out of 100, how good is small talk in an elevator?",k:"Elevator talk",a:11,f:"\"Floor two, huh?\""},
{q:"How many minutes long can a podcast be?",k:"Podcasts",a:75,f:"Two men agreeing doesn't take three hours."},
{q:"Out of 100, how good is backyard fireworks?",k:"Backyard fireworks",a:78,f:"Lose a point for every uncle involved."},
{q:"How many cousins is too many cousins?",k:"Cousins",a:31,f:"At 32 you need name tags."},
{q:"How many home runs did Barry Bonds hit in 2001?",k:"Bonds in 2001",a:73,real:1,f:"Still the single-season record."},

{q:"Out of 100, how good is jorts?",k:"Jorts",a:47,f:"He's not ready to talk about it."},
{q:"What phone battery percent should make you panic?",k:"Battery panic",a:20,f:"Red means red."},
{q:"Out of 100, how good is breakfast for dinner?",k:"Breakfast for dinner",a:92,f:"It feels illegal. That's the good part."},
{q:"How many minutes until you can leave a party without being rude?",k:"Leaving early",a:60,f:"Leave without saying bye. It's a gift to everyone."},
{q:"How many home runs did Babe Ruth hit in his career?",k:"Babe Ruth",a:714,real:1,f:"He started out as a pitcher."},
];
