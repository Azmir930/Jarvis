import os
import re

ALL_ANSWERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'all_answers.txt')

STATIC_QA = {
    'what is the capital of bangladesh': 'Dhaka is the capital and largest city of Bangladesh.',
    'why is the sky blue': 'The sky looks blue because molecules in Earth\'s atmosphere scatter blue light from the Sun more than other colors.',
    'who invented the telephone': 'Alexander Graham Bell is widely credited with inventing the first practical telephone in 1876.',
    'what is the largest ocean on earth': 'The Pacific Ocean is the largest ocean on Earth.',
    'explain photosynthesis': 'Photosynthesis is the process by which plants, algae, and some bacteria convert sunlight, carbon dioxide, and water into chemical energy, producing oxygen as a byproduct.',
    'what causes earthquakes': 'Earthquakes are usually caused when stress from moving tectonic plates is suddenly released along faults in Earth\'s crust.',
    'what is the speed of light': 'The speed of light in a vacuum is about 299,792,458 meters per second.',
    'who wrote hamlet': 'Hamlet was written by William Shakespeare.',
    'what is the tallest mountain in the world': 'Mount Everest is the tallest mountain in the world above sea level.',
    'what is the difference between weather and climate': 'Weather describes short-term conditions in the atmosphere, while climate refers to long-term average weather patterns in a region.',
    'why do seasons occur': 'Seasons occur because Earth\'s axis is tilted relative to its orbit around the Sun, changing how direct sunlight falls on each hemisphere.',
    'what is dna': 'DNA, or deoxyribonucleic acid, is the molecule that stores genetic information in living organisms.',
    'what is the purpose of the united nations': 'The United Nations exists to promote peace, security, cooperation, and respect for human rights around the world.',
    'how does a computer work': 'A computer works by processing input data with a central processing unit, using memory and software, and producing output through devices like screens or printers.',
    'what is the internet': 'The internet is a global network of connected computers and servers that communicate using standard protocols to share information.',
    'define artificial intelligence': 'Artificial intelligence is the field of creating machines or software that can perform tasks that normally require human intelligence, such as reasoning, learning, and problem solving.',
    'why do we dream': 'Scientists think dreams may help process emotions, consolidate memories, and rehearse reactions, though the exact purpose is still under study.',
    'what is gravity': 'Gravity is the force that attracts objects with mass toward each other, especially toward the center of Earth.',
    'explain the water cycle': 'The water cycle describes how water evaporates, condenses into clouds, and returns to Earth as precipitation, cycling through the environment.',
    'what is a black hole': 'A black hole is a region of space where gravity is so strong that nothing, not even light, can escape from it.',
    'why is the moon visible': 'The Moon is visible because it reflects sunlight toward Earth as it orbits our planet.',
    'what is renewable energy': 'Renewable energy comes from sources that naturally replenish, such as sunlight, wind, water, geothermal heat, and biomass.',
    'explain blockchain technology': 'Blockchain is a distributed ledger that records transactions in linked blocks, using cryptography to make the data secure and tamper-resistant.',
    'what is quantum computing': 'Quantum computing uses quantum bits and principles like superposition and entanglement to solve some problems faster than classical computers.',
    'what is cybersecurity': 'Cybersecurity is the practice of protecting computers, networks, and data from unauthorized access, theft, or damage.',
    'what is 125 × 48': '125 × 48 equals 6000.',
    'solve 3x + 5 = 20': 'x = 5.',
    'find the square root of 144': 'The square root of 144 is 12.',
    'what is the derivative of x²': 'The derivative of x² with respect to x is 2x.',
    'integrate x³': 'The integral of x³ is x⁴/4 + C.',
    'what is the pythagorean theorem': 'The Pythagorean theorem states that in a right triangle, a² + b² = c², where c is the hypotenuse.',
    'solve x² − 9 = 0': 'The solutions are x = 3 and x = -3.',
    'what is a prime number': 'A prime number is a natural number greater than 1 that has no positive divisors other than 1 and itself.',
    'find the lcm of 12 and 18': 'The least common multiple of 12 and 18 is 36.',
    'find the gcd of 24 and 36': 'The greatest common divisor of 24 and 36 is 12.',
    'what is probability': 'Probability measures how likely an event is to occur, usually as a number between 0 and 1.',
    'explain bayes theorem': 'Bayes\' theorem describes how to update the probability of a hypothesis based on new evidence.',
    'what is the fibonacci sequence': 'The Fibonacci sequence starts with 0 and 1, and each subsequent number is the sum of the previous two.',
    'what is a matrix': 'A matrix is a rectangular array of numbers arranged in rows and columns.',
    'solve 2x + 3y = 12 and x − y = 1': 'The solution is x = 3 and y = 2.',
    'what is calculus': 'Calculus is the branch of mathematics that studies change through derivatives and accumulation through integrals.',
    'find 20% of 350': '20% of 350 is 70.',
    'convert 3/4 to a percentage': '3/4 as a percentage is 75%.',
    'what is the value of π': 'The value of π is approximately 3.141592653589793.',
    'explain logarithms': 'A logarithm answers the question: to what power must a base be raised to produce a given number?',
    'what is an exponential function': 'An exponential function has the form f(x) = a·bˣ, where the variable is in the exponent.',
    'find the area of a circle with radius 7': 'The area is πr², so for radius 7 it is 49π, approximately 153.94.',
    'what is a vector': 'A vector is a quantity with both magnitude and direction.',
    'explain complex numbers': 'Complex numbers have a real part and an imaginary part, usually written as a + bi.',
    'what is linear algebra': 'Linear algebra is the study of vectors, vector spaces, and linear transformations.',
    'if all cats are animals and tom is a cat what is tom': 'Tom is an animal.',
    'a farmer has 17 sheep all but 9 die how many remain': 'Nine sheep remain.',
    'which weighs more 1 kg of iron or 1 kg of cotton': 'They both weigh the same: one kilogram.',
    'what comes next 2 4 8 16': 'The next number is 32.',
    'explain deductive reasoning': 'Deductive reasoning starts with general principles and derives specific conclusions that must be true if the premises are true.',
    'explain inductive reasoning': 'Inductive reasoning draws general conclusions from specific examples, often with some degree of uncertainty.',
    'solve the tower of hanoi problem': 'The Tower of Hanoi puzzle can be solved by moving disks recursively; the minimum number of moves for n disks is 2ⁿ - 1.',
    'can an unstoppable force meet an immovable object': 'This is a paradox; in classical logic, such an encounter is impossible because the concepts contradict each other.',
    'why is circular reasoning flawed': 'Circular reasoning is flawed because it uses the conclusion as a premise, offering no independent support.',
    'what is occams razor': 'Occam\'s Razor is the principle that the simplest explanation that fits the facts is usually the best one.',
    'explain the liar paradox': 'The liar paradox involves a statement like "This sentence is false," which cannot consistently be labeled true or false.',
    'what is confirmation bias': 'Confirmation bias is the tendency to favor information that confirms existing beliefs while ignoring contradicting evidence.',
    'what is critical thinking': 'Critical thinking is the careful evaluation of information and arguments to form a reasoned judgment.',
    'what is a logical fallacy': 'A logical fallacy is a flaw in reasoning that weakens an argument.',
    'explain the monty hall problem': 'In the Monty Hall problem, switching doors after the host reveals a goat doubles your chance of winning the car from 1/3 to 2/3.',
    'if yesterday was tomorrow what day is today': 'This is a paradoxical question with no consistent answer in ordinary time; it cannot be true in a normal calendar sequence.',
    'can a set contain itself': 'In standard set theory, a set cannot contain itself because that leads to paradoxes, though some alternative theories allow self-containing sets.',
    'what is gödels incompleteness theorem': 'Gödel\'s incompleteness theorem shows that any sufficiently powerful consistent formal system cannot prove every true statement about arithmetic.',
    'explain game theory': 'Game theory studies strategic interactions where the outcome for each participant depends on the choices of all.',
    'what is nash equilibrium': 'A Nash equilibrium is a situation where no player can improve their outcome by unilaterally changing their strategy.',
    'solve a sudoku strategy problem': 'A common Sudoku strategy is to use elimination, looking for cells with only one possible digit and scanning rows, columns, and boxes for constraints.',
    'explain paradoxes': 'A paradox is a statement or situation that contradicts itself or defies intuition.',
    'what is decision theory': 'Decision theory studies how people choose among alternatives under uncertainty and preference.',
    'what is abductive reasoning': 'Abductive reasoning infers the most likely explanation from the available evidence.',
    'can ai truly reason': 'Current AI can mimic some forms of reasoning, but whether it can truly reason like a human remains a philosophical and technical question.',
    'what is a variable': 'A variable is a named storage location in a program that can hold different values.',
    'explain oop': 'Object-oriented programming organizes code around objects with data and behavior, using classes, inheritance, and encapsulation.',
    'what is inheritance': 'Inheritance allows a class to reuse and extend the properties and methods of another class.',
    'what is polymorphism': 'Polymorphism lets code use objects of different types through a common interface, with behavior that depends on the actual type.',
    'what is recursion': 'Recursion is when a function calls itself to solve smaller instances of the same problem.',
    'what is a linked list': 'A linked list is a data structure made of nodes where each node points to the next one.',
    'what is a stack': 'A stack is a data structure that follows last-in, first-out order.',
    'what is a queue': 'A queue is a data structure that follows first-in, first-out order.',
    'what is a binary tree': 'A binary tree is a tree data structure where each node has at most two children.',
    'explain binary search': 'Binary search finds a value in a sorted list by repeatedly halving the search range.',
    'what is big-o notation': 'Big-O notation describes how an algorithm\'s runtime or space grows with input size.',
    'difference between array and vector in c++': 'In C++, arrays have fixed size while vectors are dynamic arrays that can grow and shrink.',
    'what is a hash table': 'A hash table stores key-value pairs using a hash function to compute an index into an array.',
    'explain dynamic programming': 'Dynamic programming solves problems by breaking them into overlapping subproblems and reusing their solutions.',
    'what is memoization': 'Memoization caches the results of expensive function calls to avoid repeating the same computation.',
    'write a c++ program to reverse a string': 'Example: #include <iostream>\n#include <string>\n#include <algorithm>\nint main() { std::string s = "hello"; std::reverse(s.begin(), s.end()); std::cout << s; return 0; }',
    'write python code to sort a list': 'Example: numbers = [3, 1, 2]\nnumbers.sort()\nprint(numbers)',
    'what is rest api': 'A REST API is a web service interface that uses HTTP methods to access and manipulate resources.',
    'what is json': 'JSON is a text format for exchanging data using attribute-value pairs and arrays.',
    'explain sql joins': 'SQL joins combine rows from two or more tables based on related columns.',
    'what is git': 'Git is a distributed version control system for tracking changes in source code.',
    'difference between frontend and backend': 'Frontend is the part of an application users interact with, while backend is the server-side logic and data storage.',
    'what is multithreading': 'Multithreading is running multiple threads concurrently within a program to perform tasks in parallel.',
    'explain machine learning': 'Machine learning is a field where computers learn patterns from data to make predictions or decisions.',
    'what is deep learning': 'Deep learning is a type of machine learning using neural networks with many layers.',
    'what is an atom': 'An atom is the smallest unit of an element made of protons, neutrons, and electrons.',
    'what is a molecule': 'A molecule is a group of atoms bonded together.',
    'explain evolution': 'Evolution is the process by which populations change over generations through variation and natural selection.',
    'what is natural selection': 'Natural selection is the process where organisms with beneficial traits reproduce more successfully.',
    'what is the periodic table': 'The periodic table arranges chemical elements by increasing atomic number and similar properties.',
    'what is nuclear fusion': 'Nuclear fusion is the joining of atomic nuclei to form a heavier nucleus and release energy.',
    'what is nuclear fission': 'Nuclear fission is the splitting of a heavy atomic nucleus into smaller nuclei, releasing energy.',
    'why do objects fall': 'Objects fall because gravity pulls them toward Earth\'s center.',
    'what is entropy': 'Entropy is a measure of disorder or randomness in a system.',
    'what is relativity': 'Relativity is Einstein\'s theory describing how space, time, and gravity are related.',
    'explain newtons laws': 'Newton\'s laws describe motion: inertia, force equals mass times acceleration, and action-reaction pairs.',
    'what is energy': 'Energy is the capacity to do work or cause change.',
    'what is momentum': 'Momentum is mass times velocity and describes how much motion an object has.',
    'why is the earth round': 'Earth is roughly spherical because gravity pulls matter toward the center from all directions.',
    'what causes tides': 'Tides are caused mainly by the Moon\'s gravity and, to a lesser extent, the Sun\'s gravity.',
    'what is the ozone layer': 'The ozone layer is a region of the upper atmosphere that absorbs most of the Sun\'s ultraviolet radiation.',
    'what is climate change': 'Climate change refers to long-term changes in Earth\'s climate, often driven by human greenhouse gas emissions.',
    'what is dark matter': 'Dark matter is unseen matter inferred from its gravitational effects on galaxies.',
    'what is dark energy': 'Dark energy is a mysterious force causing the universe\'s expansion to accelerate.',
    'what is a neutron star': 'A neutron star is an extremely dense remnant of a massive star that exploded as a supernova.',
    'what is antimatter': 'Antimatter is composed of particles that have the opposite charge of normal matter particles.',
    'what is a virus': 'A virus is a tiny infectious agent that can replicate only inside the cells of living organisms.',
    'what is a vaccine': 'A vaccine stimulates the immune system to protect against a specific disease.',
    'explain crispr': 'CRISPR is a gene-editing technology that can precisely modify DNA sequences in living cells.',
    'what is biotechnology': 'Biotechnology uses living organisms or systems to develop useful products and technologies.',
    'who was napoleon': 'Napoleon Bonaparte was a French military leader who became Emperor of France in the early 19th century.',
    'what caused world war i': 'World War I was triggered by the assassination of Archduke Franz Ferdinand and fueled by alliances, militarism, imperialism, and nationalism.',
    'what caused world war ii': 'World War II grew from the rise of Nazi Germany, unresolved issues from World War I, and aggressive expansion by Germany, Italy, and Japan.',
    'what was the cold war': 'The Cold War was a period of political tension between the United States and the Soviet Union after World War II.',
    'who was julius caesar': 'Julius Caesar was a Roman general and statesman who played a key role in the fall of the Roman Republic.',
    'what was the roman empire': 'The Roman Empire was the state ruled by emperors that controlled much of Europe, North Africa, and the Middle East for centuries.',
    'what was the renaissance': 'The Renaissance was a cultural movement in Europe from the 14th to 17th century that revived art, science, and learning.',
    'who was leonardo da vinci': 'Leonardo da Vinci was an Italian artist and inventor famous for works like the Mona Lisa and The Last Supper.',
    'what was the industrial revolution': 'The Industrial Revolution was a period of rapid industrialization in the 18th and 19th centuries powered by machines and factories.',
    'who was mahatma gandhi': 'Mahatma Gandhi was an Indian leader who used nonviolent resistance to help India gain independence from Britain.',
    'what was the french revolution': 'The French Revolution was an uprising from 1789 to 1799 that overthrew the monarchy and established a republic in France.',
    'who discovered america': 'Christopher Columbus is traditionally credited with reaching the Americas in 1492, though indigenous peoples were already living there.',
    'what was the silk road': 'The Silk Road was a network of trade routes connecting Asia and Europe, used to exchange goods, ideas, and culture.',
    'what was the ottoman empire': 'The Ottoman Empire was a powerful empire centered in modern-day Turkey that lasted from the 14th to early 20th century.',
    'who was alexander the great': 'Alexander the Great was a Macedonian king who created one of the largest empires of the ancient world.',
    'what was the great depression': 'The Great Depression was a severe global economic downturn that began in 1929 and lasted through the 1930s.',
    'what caused the fall of rome': 'The fall of Rome involved internal instability, economic troubles, invasions by barbarian tribes, and military decline.',
    'what was the space race': 'The Space Race was the Cold War competition between the United States and the Soviet Union to explore space.',
    'who was abraham lincoln': 'Abraham Lincoln was the 16th U.S. president who led the nation through the Civil War and abolished slavery.',
    'what was the berlin wall': 'The Berlin Wall was a barrier built in 1961 dividing East and West Berlin until it fell in 1989.',
    'what was the magna carta': 'The Magna Carta is a 1215 document that limited the power of the English king and established legal rights.',
    'what was the enlightenment': 'The Enlightenment was an 18th-century intellectual movement emphasizing reason, science, and individual rights.',
    'what was the american revolution': 'The American Revolution was the conflict in which the thirteen American colonies gained independence from Britain.',
    'what was the treaty of versailles': 'The Treaty of Versailles was the 1919 peace agreement that officially ended World War I and imposed terms on Germany.',
    'what was the cuban missile crisis': 'The Cuban Missile Crisis was a 1962 standoff between the United States and the Soviet Union over Soviet missiles in Cuba.',
    'write a story about a robot king': 'Once upon a time, a robot king ruled a city of machines but learned kindness when a child showed him how to care for others.',
    'create a fantasy world': 'Imagine a world of floating islands, glowing forests, and friendly sky whales traveling between cities of crystal.',
    'invent a new sport': 'A new sport could be hoverball, where teams use jet boots to score by passing a glowing orb through moving goals.',
    'design a futuristic city': 'A futuristic city could have vertical gardens, autonomous vehicles, solar glass towers, and public spaces built around water and green spaces.',
    'write a poem about ai': 'A poem about AI might celebrate machines learning from light, weaving patterns of thought through day and night.',
    'create a superhero': 'A superhero could be Lumina, who draws energy from the sun and uses it to heal people and protect the planet.',
    'invent a new language': 'A new language could use simple symbols, melodic sounds, and clear rules so people from many cultures can learn it easily.',
    'describe life on mars': 'Life on Mars would feel cold and dusty, with red rocks everywhere and habitats designed to protect people from the thin atmosphere.',
    'write a sci-fi movie plot': 'In a sci-fi movie, explorers discover an ancient machine on a distant planet that changes reality and forces them to choose between home and discovery.',
    'create a time-travel paradox': 'A time-travel paradox arises when someone goes back in time and prevents their own journey, creating a contradiction in events.',
    'design an alien species': 'An alien species could be intelligent gas-filled beings that communicate with colors and float above their world.',
    'write a mystery story': 'A mystery story follows a detective unraveling clues after a priceless artifact disappears during a stormy night.',
    'create a magical artifact': 'A magical artifact could be a ring that lets its wearer understand any language and mend broken things with light.',
    'invent a board game': 'A board game could mix strategy with storytelling, where players build kingdoms and complete quests using cards and dice.',
    'write a horror story': 'A horror story might follow a family trapped in an old house where shadows move and whispers come from the walls.',
    'create a mythological creature': 'A mythological creature could be a winged lion with a serpent tail that guards hidden treasures in the forest.',
    'design a space station': 'A space station could spin to create gravity, include gardens and laboratories, and host people from many nations.',
    'write a dialogue between ai and a human': 'Human: "Can you help me understand this?" AI: "I can explain what I know and learn from your questions."',
    'create a new holiday': 'A new holiday could celebrate kindness and community with shared meals, music, and acts of service.',
    'invent a new technology': 'A new technology could be wearable translators that instantly convert speech into any language.',
    'write a fairy tale': 'A fairy tale could tell of a humble child who finds a magical key that opens doors to wonder and friendship.',
    'create a dystopian society': 'A dystopian society could be one where people rely on strict technology rules to monitor behavior and limit freedom.',
    'create a utopian society': 'A utopian society could be one where people live in harmony, share resources fairly, and care for the planet.',
    'write a comedy sketch': 'A comedy sketch could follow a confused robot trying to take over a bakery but keeps mixing up cakes and computers.',
    'invent a new musical instrument': 'A new instrument could combine strings and light, playing notes when players wave glowing fingers in the air.',
    'what is morality': 'Morality is a system of principles that helps people decide right from wrong.',
    'what is free will': 'Free will is the idea that people can make choices independently, not simply follow predetermined rules.',
    'is lying ever justified': 'Many people say lying can sometimes be justified to prevent harm, but it depends on the situation and values involved.',
    'what makes an action good': 'An action is often considered good when it helps others, respects rights, and causes less harm.',
    'can ai be conscious': 'Most experts agree current AI does not have consciousness, though the question of future conscious machines is still debated.',
    'what is utilitarianism': 'Utilitarianism is an ethical theory that says the best action is the one that creates the greatest good for the greatest number.',
    'what is existentialism': 'Existentialism is a philosophy that emphasizes individual freedom, choice, and responsibility in creating meaning.',
    'what is determinism': 'Determinism is the idea that every event is caused by previous events and natural laws, leaving no room for random choice.',
    'what is justice': 'Justice is the principle of fairness and equal treatment under the law.',
    'what are human rights': 'Human rights are basic rights and freedoms that belong to every person simply because they are human.',
    'should ai have rights': 'Whether AI should have rights depends on whether it is conscious and capable of experiences, a complex ethical question.',
    'is privacy a human right': 'Many people and legal systems recognize privacy as a fundamental human right.',
    'what is the meaning of life': 'Different cultures and philosophies offer various answers, but many say meaning comes from relationships, purpose, and values.',
    'what is consciousness': 'Consciousness is the awareness of oneself and the ability to have experiences.',
    'can machines think': 'Machines can perform tasks that resemble thinking, but whether they truly think like humans is debated.',
    'what is the trolley problem': 'The trolley problem is an ethics thought experiment about whether to sacrifice one person to save several others.',
    'should autonomous weapons exist': 'Many ethicists are concerned about autonomous weapons because they remove human judgment from life-or-death decisions.',
    'is immortality desirable': 'Immortality raises questions about meaning, resources, and whether endless life would be desirable.',
    'what is personal identity': 'Personal identity is what makes a person the same individual over time, including memories and character.',
    'can morality be objective': 'Some philosophers argue morality can be objective, while others say it depends on culture and personal values.',
    'is knowledge certain': 'Most philosophers say very little knowledge is absolutely certain, though some facts can be highly reliable.',
    'what is truth': 'Truth is a statement or idea that accurately matches reality or facts.',
    'what is wisdom': 'Wisdom is using knowledge and experience to make good choices and understand deeper meanings.',
    'what responsibilities do ai developers have': 'AI developers should build systems that are safe, fair, transparent, and respect privacy and human rights.',
    'how should humanity prepare for advanced ai': 'Humanity should prepare by creating ethical rules, investing in education, and ensuring AI benefits everyone.',
}


def normalize_question(question: str) -> str:
    question = question.lower().strip()
    question = re.sub(r"[^a-z0-9\s]", '', question)
    question = re.sub(r'\s+', ' ', question).strip()
    return question


def load_static_answers() -> dict[str, str]:
    qa_map = {}
    if not os.path.exists(ALL_ANSWERS_FILE):
        return STATIC_QA

    with open(ALL_ANSWERS_FILE, 'r', encoding='utf-8') as answer_file:
        current_question = None
        current_answer_lines = []
        for raw_line in answer_file:
            line = raw_line.strip()
            if not line:
                if current_question and current_answer_lines:
                    qa_map[normalize_question(current_question)] = ' '.join(current_answer_lines).strip()
                current_question = None
                current_answer_lines = []
                continue

            if line.startswith('Q:'):
                if current_question and current_answer_lines:
                    qa_map[normalize_question(current_question)] = ' '.join(current_answer_lines).strip()
                current_question = line[2:].strip()
                current_answer_lines = []
            elif line.startswith('A:') and current_question is not None:
                current_answer_lines.append(line[2:].strip())
            elif current_question is not None:
                current_answer_lines.append(line)

        if current_question and current_answer_lines:
            qa_map[normalize_question(current_question)] = ' '.join(current_answer_lines).strip()

    return qa_map or STATIC_QA


STATIC_QA = load_static_answers()


def get_static_answer(question: str) -> str | None:
    key = normalize_question(question)
    answer = STATIC_QA.get(key)
    if answer:
        return answer

    for stored_key, stored_answer in STATIC_QA.items():
        if stored_key in key or key in stored_key:
            return stored_answer

    return None
