-- Cold boot with tools/routes/boot.txt. Log the active NFTR and source
-- character at the ARM9 glyph lookup, before conversion to a glyph index.
local seen = {}
L.on_exec(0x02034494, function()
  local font = memory.readdword(memory.getregister("arm9.r0"))
  local code = memory.getregister("arm9.r1")
  local caller = memory.getregister("arm9.r14")
  local key = string.format("%08X/%08X", font, caller)
  seen[key] = (seen[key] or 0) + 1
  if seen[key] <= 60 then
    local glyphs = memory.readdword(font + 8)
    L.log(string.format("%d FINF/LR=%s CGLP=%08X flags=%02X char=%04X",
      L.frame, key, glyphs, memory.readbyte(glyphs + 7), code))
  end
end)
