const express = require('express');
const Tournament = require('../models/Tournament');
const Match = require('../models/Match');
const { auth, permit } = require('../middleware/auth');
const router = express.Router();

router.post('/', auth, permit('organizer','admin'), async (req,res)=>{
  const t = new Tournament(req.body);
  await t.save();
  res.json(t);
});

router.get('/', async (req,res)=>{
  const list = await Tournament.find().populate('organizer','name');
  res.json(list);
});

router.get('/:id', async (req,res)=>{
  const t = await Tournament.findById(req.params.id).populate('teams matches');
  res.json(t);
});

router.get('/:id/matches', async (req,res)=>{
  const matches = await Match.find({ tournament: req.params.id }).populate('teamA teamB');
  res.json(matches);
});

module.exports = router;
