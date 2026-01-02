# Name: Erin Stacey
###########
#Enter initial population size: 250
#Enter maximum number of generations: 100000
#Choose parent selection method (r/t): t
#Enter tournament size: 8
#Choose crossover method (one/mul/uniform): one
#Choose mutations (comma-separated: r,sw,sc,in): r,sw,sc,in
#Enter mutation rate (e.g., 0.05 for 5%): 0.16
#Choose fitness metric (cc, cp, adf, sdf): cp
#No exact solution found using cp. Closest result: To be, oB not to be, that is the question.

#Final solution using cp: To be, oB not to be, that is the question.
import random

# CHAR_SET includes all characters required for the target phrase
CHAR_SET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ ,."

def SelectionSample(popSizeN, nElements):
    selected = []
    t = 0
    m = 0
    for i in range(len(popSizeN)):
        U = random.uniform(0, 1)
        if ((len(popSizeN) - t) * U >= nElements - m):
            t += 1
            continue
        else:
            selected.append(i)
            m += 1
            t += 1
            if(m < nElements):
                return selected
    return selected
def Shuffling(tChars):
    j = len(tChars)
    while j > 1:
        U = random.uniform(0, 1)
        k = math.floor(j * U)
        tChars[k], tChars[j - 1] = tChars[j - 1], tChars[k]
        j -= 1
    return tChars
def fitness_functions(chromosome, target, available_characters):
    correct_characters = sum(chromosome.count(char) for char in set(target))
    correct_positions = sum(1 for ch, t in zip(chromosome, target) if ch == t)
    distances = []
    for ch, t in zip(chromosome, target):
        if ch in available_characters and t in available_characters:
            dist = available_characters.index(ch) - available_characters.index(t)
            distances.append(dist)
        else:
            distances.append(float('inf'))
    adf = sum(abs(d) for d in distances if d != float('inf'))
    signed_distance_fitness = sum(d for d in distances if d != float('inf'))
    return {
        "cc": correct_characters,
        "cp": correct_positions,
        "adf": adf,
        "sdf": signed_distance_fitness
    }

def fitness(chromosome, target, fitness_metric):
    results = fitness_functions(chromosome, target, CHAR_SET)
    return results[fitness_metric]

def intPop(N, chromlength):
    return [''.join(random.choices(CHAR_SET, k=chromlength)) for i in range(N)]

def roulette(pop, fitness_scores):
    total_fit = sum(fitness_scores)
    if total_fit == 0:
        return random.sample(pop, 2)
    normalized_scores = [score / total_fit for score in fitness_scores]
    accumulated_scores = [sum(normalized_scores[:i + 1]) for i in range(len(normalized_scores))]
    parents = []
    for b in range(2):
        U = random.random()
        for i, score in enumerate(accumulated_scores):
            if score >= U:
                parents.append(pop[i])
                break
    return parents

def tournament(pop, fit, tournamentSiz):
    selected = []
    for i in range(2):
        competitors = random.sample(list(zip(pop, fit)), tournamentSiz)
        selected.append(max(competitors, key=lambda x: x[1])[0])
    return selected

# Crossover methods
def onePoint(p1, p2):
    point = random.randint(1, len(p1) - 1)
    return p1[:point] + p2[point:]

def mulPoint(p1, p2, points=2):
    points = sorted(random.sample(range(1, len(p1)), points))
    child = ""
    for i in range(len(points) + 1):
        start = points[i - 1] if i > 0 else 0
        end = points[i] if i < len(points) else len(p1)
        child += p1[start:end] if i % 2 == 0 else p2[start:end]
    return child

def uniformCross(p1, p2):
    return "".join(p1[i] if random.random() < 0.5 else p2[i] for i in range(len(p1)))

# Mutation methods
def randomResetm(chromosome):
    index = random.randint(0, len(chromosome) - 1)
    new_gene = random.choice(CHAR_SET)
    return chromosome[:index] + new_gene + chromosome[index + 1:]

def swapMutation(chromosome):
    i, j = random.sample(range(len(chromosome)), 2)
    chromosome = list(chromosome)
    chromosome[i], chromosome[j] = chromosome[j], chromosome[i]
    return "".join(str(gene) for gene in chromosome)

def scrambleMutation(chromosome):
    i, j = sorted(random.sample(range(len(chromosome)), 2))
    scrambled = random.sample(chromosome[i:j], len(chromosome[i:j]))
    return chromosome[:i] + "".join(scrambled) + chromosome[j:]

def inverMutation(chromosome):
    i, j = sorted(random.sample(range(len(chromosome)), 2))
    inverted = chromosome[i:j][::-1]
    return chromosome[:i] + inverted + chromosome[j:]

def applyMutations(chromosome, mutations, mutation_rate=0.05):
    for mutation in mutations:
        if random.random() < mutation_rate: 
            chromosome = mutation(chromosome)
    return chromosome

def survivorSelect(population, fitness_scores, num_survivors):
    sorted_pop = sorted(zip(population, fitness_scores), key=lambda x: x[1], reverse=True)
    survivors = sorted_pop[:num_survivors]
    return [chrom for chrom, b in survivors], [fit for i, fit in survivors]

def terminationCon(bestFit, maxGen, targetLen, currGen):
    return bestFit == targetLen or currGen >= maxGen

def genAlgorithm(target, 
                 populationSize, 
                 parentSelMethod, 
                 crossMethod, 
                 mutMethods,  
                 surSelectMethod, 
                 maxGen, 
                 fitness_metric, 
                 tournamentSiz=None, 
                 mutation_rate=0.05):
    n = len(target)
    population = intPop(populationSize, n)

    bestChrom = None
    bestFitScore = -1

    for generation in range(maxGen):
        fitness_scores = [fitness(chromosome, target, fitness_metric) for chromosome in population]
        curBestFit = max(fitness_scores)
        if curBestFit > bestFitScore:
            bestFitScore = curBestFit
            bestChrom = population[fitness_scores.index(curBestFit)]

        if terminationCon(curBestFit, maxGen, n, generation):
            return bestChrom

        if parentSelMethod == "r":
            parents = roulette(population, fitness_scores)
        elif parentSelMethod == "t":
            parents = tournament(population, fitness_scores, tournamentSiz)

        child = crossMethod(parents[0], parents[1])
        child = applyMutations(child, mutMethods, mutation_rate)  

        population, fitness_scores = survivorSelect(
            population + [child], 
            fitness_scores + [fitness(child, target, fitness_metric)], 
            populationSize
        )

    print(f"No exact solution found using {fitness_metric}. Closest result: {bestChrom}")
    return bestChrom


target = "To be, or not to be, that is the question."
populationSize = int(input("Enter initial population size: "))
maxGen = int(input("Enter maximum number of generations: "))
parentSelMethod = input("Choose parent selection method (r/t): ")
if parentSelMethod == "t":
    tournamentSiz = int(input("Enter tournament size: "))
else:
    tournamentSiz = None
crossMethodCh = input("Choose crossover method (one/mul/uniform): ")
if crossMethodCh == "mul":
    num_points = int(input("Enter the number of points for multi-point crossover: "))
else:
    num_points = None
mutationCh = input("Choose mutations (comma-separated: r,sw,sc,in): ").split(",")
mutation_rate = float(input("Enter mutation rate (e.g., 0.05 for 5%): "))
fitnessMetric = input("Choose fitness metric (cc, cp, adf, sdf): ")

crossMethodMap = {"one": onePoint, "mul": lambda p1, p2: mulPoint(p1, p2, num_points), "uniform": uniformCross}
mutMethodMap = {"r": randomResetm, "sw": swapMutation, "sc": scrambleMutation, "in": inverMutation}

selectedMutations = [mutMethodMap[mut] for mut in mutationCh if mut in mutMethodMap]

solution = genAlgorithm(
    target=target,
    populationSize=populationSize,
    parentSelMethod=parentSelMethod,
    crossMethod=crossMethodMap[crossMethodCh],
    mutMethods=selectedMutations,
    surSelectMethod=survivorSelect,
    maxGen=maxGen,
    fitness_metric=fitnessMetric,
    tournamentSiz=tournamentSiz,
    mutation_rate=mutation_rate
)

if solution:
    print(f"\nFinal solution using {fitnessMetric}: {solution}")
else:
    print("The target phrase was not found.")

