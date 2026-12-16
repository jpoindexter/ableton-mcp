# AbletonMCP TODO

## Completed

- [x] Add 200+ LOM commands to Remote Script
- [x] Document the REST allowlist and validate its command arguments
- [x] Create comprehensive MANUAL.md with techno tutorial
- [x] Align Max tool advertisements with their supported Live operations
- [x] Fix M4L device binary format (AMPF container)
- [x] Fix M4L dropdown and compact layout
- [x] Add freeze_track, flatten_track, unarm_all, move_device_left/right
- [x] Add pagination to list endpoints (scenes, tracks, device params)
- [x] Add MCP tools for missing commands
- [x] Fix unbounded Queue (maxsize=10)
- [x] Push all changes to git

## Medium Priority

### Testing
- [x] Verify published Audio and MIDI devices with Ollama, LM Studio and Local API
- [x] Verify ChatGPT subscription reads and controlled API routes. Hosted API calls and Bionic remain untested. [Provider qualification](https://trello.com/c/NnJPemIx)
- [x] Test MCP registration and dispatch for the new commands

### Documentation
- [x] Update README with latest feature count
- [x] Add a released-device screenshot to the [setup guide](AbletonMCP_M4L/README.md#with-a-local-model)

## Low Priority

### Performance
- [ ] Connection pooling
- [ ] Request caching for GET commands

### Future Ideas
- [x] Package a MIDI Effect with direct MIDI pass-through alongside the Audio Effect
- [ ] WebSocket support for real-time updates
- [x] Search device preset children by name and load a selected preset
