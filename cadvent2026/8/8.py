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

    def interval(self,n):
        return math.ceil((math.sqrt(8 * n + 1) - 1) / 2)

    """
        let S be the seed, and let p be the 1-based position in the appended output
        also set m = p − 1 so positions start at 0 because i cant be bothered to count lmoa
        iteration N appends N letters. Before iteration N, the number already appended is
        T(N−1) = N(N−1)/2.
        and the new iteration has a maximum of N(N+1)/2 aka Nth central polygonal number
        therefore step N contains output position m exactly when
        N(N−1)/2 ≤ m < N(N+1)/2
        
        therefore choose the smallest N for which N(N+1)/2 > m
        
        let j = m − T(N-1)
        
        the original slice starts at pos N−1 and has len N
        because the slice is reversed, its j-th output character is in position N−1−j within the slice
        so its position in the existing string is
        q = (N−1) + (N−1−j) = 2N−2−j
        
        if q is inside the seed, 
        that seed character is the answer
        else, q points into the appended portion of the existing string whose positions start after the seed
        turn q to a position in the appended output by 
        m = q − length(seed)
        then repeat until q is within the seed
    """

    def character_at(self,n, seed)-> str:
        if n < 1:
            raise ValueError("Position must be positive.")

        m = n - 1  # zero-based position in the appended output

        while True:
            # find step containing m
            N = (math.isqrt(8 * (m + 1) + 1) - 1) // 2
            if N * (N + 1) // 2 < m + 1: # choose the smallest N for which N(N+1)/2 > m
                N += 1

            j = m - N * (N - 1) // 2
            s_n = 2 * N - 2 - j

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