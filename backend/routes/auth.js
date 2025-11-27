const express = require('express');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { SECRET } = require('../middleware/auth');
const User = require('../models/User');
const router = express.Router();

router.post('/register', async (req, res) => {
  try {
    const { name, email, password, role } = req.body;
    if (!name || !email || !password || !role) return res.status(400).send('Missing fields');
    const existing = await User.findOne({ email });
    if (existing) return res.status(400).send('Email exists');
    const hash = await bcrypt.hash(password, 10);
    const u = new User({ name, email, passwordHash: hash, role });
    await u.save();
    res.json({ message: 'OK' });
  } catch (e) { res.status(500).send('err'); }
});

router.post('/login', async (req, res) => {
  try {
    const { email, password } = req.body;
    const u = await User.findOne({ email });
    if (!u) return res.status(401).send('Invalid');
    const match = await bcrypt.compare(password, u.passwordHash);
    if (!match) return res.status(401).send('Invalid');
    const token = jwt.sign({ id: u._id, role: u.role }, SECRET, { expiresIn: '8h' });
    res.json({ token, role: u.role, name: u.name });
  } catch (e) { res.status(500).send('err'); }
});

module.exports = router;
