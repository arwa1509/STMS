const express = require('express');
const Leaderboard = require('../models/Leaderboard');
const router = express.Router();

router.get('/:tournamentId', async (req,res)=>{
  const lb = await Leaderboard.findOne({ tournament: req.params.tournamentId }).populate('rankings.team');
  if(!lb) return res.json({ rankings: [] });
  res.json(lb);
});

module.exports = router;
