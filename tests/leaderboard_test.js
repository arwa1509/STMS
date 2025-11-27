
const { expect } = require("chai");

function updateLeaderboard(score1, score2) {
    if (score1 > score2) return { p1: 3, p2: 0 };
    if (score2 > score1) return { p1: 0, p2: 3 };
    return { p1: 1, p2: 1 };
}

describe("Match Result Logic", () => {
    it("should assign win correctly", () => {
        const result = updateLeaderboard(160, 120);
        expect(result.p1).to.equal(3);
        expect(result.p2).to.equal(0);
    });

    it("should assign draw correctly", () => {
        const result = updateLeaderboard(140, 140);
        expect(result.p1).to.equal(1);
        expect(result.p2).to.equal(1);
    });

    it("should assign loss correctly", () => {
        const result = updateLeaderboard(100, 150);
        expect(result.p1).to.equal(0);
        expect(result.p2).to.equal(3);
    });
});
