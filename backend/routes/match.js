const express = require('express');
const Match = require('../models/Match');
const Tournament = require('../models/Tournament');
const Team = require('../models/Team');
const { auth, permit } = require('../middleware/auth');

const router = express.Router();

// Organizer schedules a match
router.post('/schedule', auth, permit('organizer','admin'), async (req,res)=>{
  const { tournamentId, teamA, teamB, datetime, venue } = req.body;
  const m = new Match({ tournament: tournamentId, teamA, teamB, datetime, venue });
  await m.save();
  await Tournament.findByIdAndUpdate(tournamentId, { $push: { matches: m._id }});
  res.json(m);
});

// Update live score (organizer)
router.post('/:id/score', auth, permit('organizer','admin'), async (req,res)=>{
  const match = await Match.findById(req.params.id);
  if(!match) return res.status(404).send('no match');
  match.score = req.body.score;
  match.status = req.body.status || match.status;
  await match.save();
  req.app.get('io').to(`tournament_${match.tournament}`).emit('score_update', match);
  res.json(match);
});

// Publish results (organizer)
router.post('/:id/publish', auth, permit('organizer','admin'), async (req,res)=>{
  const match = await Match.findById(req.params.id);
  if(!match) return res.status(404).send('no match');
  match.score = req.body.score || match.score;
  match.status = 'finished';
  match.resultPublished = true;
  await match.save();
  // Update team stats & leaderboard
  await updateTeamsAndLeaderboard(req.app, match);
  req.app.get('io').to(`tournament_${match.tournament}`).emit('match_updated', match);
  res.json(match);
});

async function updateTeamsAndLeaderboard(app, match) {
  const TeamModel = require('../models/Team');
  const Leaderboard = require('../models/Leaderboard');
  const tA = await TeamModel.findById(match.teamA);
  const tB = await TeamModel.findById(match.teamB);
  const a = match.score.teamA, b = match.score.teamB;
  // basic points: win=3, draw=1, loss=0
  tA.stats.played++; tB.stats.played++;
  if (a > b) { tA.stats.won++; tA.stats.points += 3; tB.stats.lost++; }
  else if (a < b) { tB.stats.won++; tB.stats.points += 3; tA.stats.lost++; }
  else { tA.stats.draw++; tB.stats.draw++; tA.stats.points +=1; tB.stats.points +=1; }
  await tA.save(); await tB.save();
  // recompute leaderboard for tournament
  const teams = await TeamModel.find({ tournament: match.tournament }).sort({ 'stats.points': -1 });
  const rankings = teams.map(t=>({
    team: t._id, points: t.stats.points, played: t.stats.played, won:t.stats.won, lost:t.stats.lost, draw:t.stats.draw
  }));
  await Leaderboard.findOneAndUpdate({ tournament: match.tournament },
    { tournament: match.tournament, rankings, updatedAt: new Date() },
    { upsert: true });
  app.get('io').to(`tournament_${match.tournament}`).emit('leaderboard_updated', { rankings });
}

module.exports = router;
