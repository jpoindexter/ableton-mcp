# AbletonMCP TODO

## Completed

- [x] Add 200+ LOM commands to Remote Script
- [x] Update REST API whitelist with all commands
- [x] Create comprehensive MANUAL.md with techno tutorial
- [x] Update M4L device with 200+ tools
- [x] Fix M4L device binary format (AMPF container)
- [x] Fix M4L dropdown and compact layout
- [x] Add freeze_track, flatten_track, unarm_all, move_device_left/right
- [x] Add pagination to list endpoints (scenes, tracks, device params)
- [x] Add MCP tools for missing commands
- [x] Fix unbounded Queue (maxsize=10)
- [x] Push all changes to git

## Medium Priority

### Testing
- [x] Test the local M4L candidate with Ollama end-to-end. Recheck the published device on the [qualification card](https://trello.com/c/NnJPemIx)
- [ ] Test M4L device with OpenAI/Claude/Groq
- [x] Test MCP registration and dispatch for the new commands

### Documentation
- [x] Update README with latest feature count
- [x] Add a verified M4L device screenshot to the [setup guide](AbletonMCP_M4L/README.md#with-a-local-model)

## Low Priority

### Performance
- [ ] Connection pooling
- [ ] Request caching for GET commands

### Future Ideas
- [ ] MIDI Effect version of M4L device (no audio passthrough needed)
- [ ] WebSocket support for real-time updates
- [ ] Preset browser integration
