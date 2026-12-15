-- Dump DS OBJ and BG VRAM (main and sub engines) at frame AT (default 1400) to DIR/vram_*.bin.
-- python -X utf8 "$SKILL/scripts/emu.py" ROM --out DIR --route tools/routes/boot.txt --script tools/debug/vramdump.lua --var AT=1400
local at = AT or 1400
local regions = {
  {"obj_main", 0x06400000, 0x40000}, {"obj_sub", 0x06600000, 0x20000},
  {"bg_main", 0x06000000, 0x80000}, {"bg_sub", 0x06200000, 0x20000},
  {"pal", 0x05000000, 0x800}, {"oam", 0x07000000, 0x800},
  {"io_main", 0x04000000, 0x60}, {"io_sub", 0x04001000, 0x60},
}
L.on_frame(function(n)
  if n ~= at then return end
  for _, r in ipairs(regions) do
    local f = assert(io.open(OUT .. "vram_" .. r[1] .. ".bin", "wb"))
    local chunk = {}
    for a = r[2], r[2] + r[3] - 1 do
      chunk[#chunk + 1] = string.char(memory.readbyte(a))
      if #chunk == 4096 then f:write(table.concat(chunk)); chunk = {} end
    end
    f:write(table.concat(chunk))
    f:close()
  end
  L.log("VRAM dumped at " .. n)
end)
