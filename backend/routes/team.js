const express = require('express');
const Team = require('../models/Team');
const User = require('../models/User');
const { auth, permit } = require('../middleware/auth');

const router = express.Router();

router.post('/', auth, permit('organizer','admin'), async (req,res)=>{
  const t = new Team(req.body);
  await t.save();
  res.json(t);
});

router.put('/:id/join', auth, permit('participant'), async (req,res)=>{
  const team = await Team.findById(req.params.id);
  if(!team) return res.status(404).send('no team');
  team.members.push(req.user._id);
  await team.save();
  const user = await User.findById(req.user._id);
  user.teamId = team._id;
  await user.save();
  res.json(team);
});

module.exports = router;
