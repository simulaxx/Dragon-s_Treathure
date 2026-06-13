# Dragon's Treasure: Armor System Roadmap
## Objective
Implement a dynamic armor system where equipped items (chestplates, helmets, etc.) are visually rendered on the player sprite, synchronized with animations.
## Current Progress
- [x] Initial roadmap created.
- [x] Repository cloned and `feature/armor-system` branch created.
- [x] Updated `Creatures.py` with `chestplate_overlay` synchronization logic.
- [x] Integrated inventory right-click support for equipping armor.
- [x] **Damage Calculation Logic**: Implemented flat damage reduction formula in `Creatures.py` with a minimum 1 damage floor.
- [x] **Armor UI Placeholders**: Added defense value rendering to the HUD in `InventoryManager.py`.
- [x] **Bald Sprite Fallback Logic**: Implemented robust suffix-based folder fallback in `Animator.py` and `Creatures.py`.
## New Requirements
- **Helmet/Hair Clipping Prevention**: When a helmet is equipped, the player's base sprites/animations must swap to a "bald" version. This prevents long hair from clipping through the helmet model.
	- *Implementation Detail*: The `Animator` should support a directory suffix modifier (e.g., `_bald`) triggered by the helmet equipment state.
## Next Steps
- [x] Implement helmet overlay rendering in `Creatures.py`.
- [x] Integrate the `_bald` sprite swapping logic in the `Player` class and `Animator`.
- [ ] Create/Assign "bald" versions of player sprites in the assets folder.
- [ ] Test synchronization of multiple armor layers (Helmet + Chestplate).
- [ ] Drop in remaining sprite assets for all armor tiers (Iron, Gold, Diamond).