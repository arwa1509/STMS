const mongoose = require('mongoose');

const LeaderboardSchema = new mongoose.Schema({
  tournament: { type: mongoose.Schema.Types.ObjectId, ref: 'Tournament', unique: true },
  rankings: [{
    team: { type: mongoose.Schema.Types.ObjectId, ref: 'Team' },
    points: Number,
    played: Number,
    won: Number,
    lost: Number,
    draw: Number
  }],
  updatedAt: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Leaderboard', LeaderboardSchema);
