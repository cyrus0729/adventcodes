import math

txt = open("./I8.txt").read().split("\n")

"""
    i knew it dude lets fucking go
    i knew we had to make an algorithm that doesnt build the string itself
"""

class solver:
    def __init__(self):
        self.seed = txt[0][6:]
        self.start = int(txt[1][16:])
        self.len = int(txt[2][17:])
        self.S = len(self.seed)
        print(self.seed,self.start,self.len)

    def interval(self,n): # deprecated, just for reference
        return math.ceil((math.sqrt(8 * n + 1) - 1) / 2)

    """
        let S be the seed, and let p be the 1-based position in the appended output
        also set m = p − 1 so positions start at 0 because i cant be bothered to count lmoa
        iteration N appends N letters. before iteration N, the number already appended is
        T(N−1) = N(N−1)/2
        
        for an appended index m, to find the iteration N we're in we have to find N such that
        T(N) > m (lower bound), we can consider this the "big" index
        j = m - T(N-1) is the "small" index where j is the index of m relative to the iteration
        and reversing the slice means that the character index sliced q is
        q = (N-1)+(N-1-j)=2N-2-j
        if q>len(S) that means we're still not there yet
        repeat the calculation where q is the new position to be found
        until q is within the seed
        this will eventually lead to the seed because the slice must exist at any iteration
        therefore the reference points to an already appended slice, moving backwards until reachign the seed
    """

    def character_at(self,n, seed)-> str:
        if n < 1:
            raise ValueError("position must be positive")

        m = n - 1  # zero-based position in the appended output

        while True:
            # find step containing m
            N = (math.isqrt(8 * (m + 1) + 1) - 1) // 2
            if N * (N + 1) // 2 < m + 1: # choose the smallest N for which T(N) > m
                N += 1 # this shouldnt loop for long unless n is galactic (10e50+)

            j = m - N * (N - 1) // 2 # find the small index !
            s_n = 2 * N - 2 - j # the actual  index

            if s_n < len(seed): # q is inside the seed, we're done
                return seed[s_n]

            # follow the source position back into the appended output
            m = s_n - len(seed)

    def solve1(self):
        print(''.join([self.character_at(i, self.seed) for i in range(self.start-self.S,self.start+self.len-self.S)]))
    def solve2(self):
        print(''.join([self.character_at(i, self.seed) for i in range(self.start-self.S+100000000000000,self.start+self.len-self.S++100000000000000)]))

s=solver()
s.solve2()