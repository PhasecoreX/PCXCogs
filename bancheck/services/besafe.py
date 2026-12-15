"""Ban lookup for BeSafe Network."""

from urllib.parse import urljoin

import aiohttp
from redbot.core import __version__ as redbot_version

from .dto.lookup_result import LookupResult

user_agent = (
    f"Red-DiscordBot/{redbot_version} BanCheck (https://github.com/PhasecoreX/PCXCogs)"
)


class BeSafe:
    """Ban lookup for BeSafe Network."""

    SERVICE_NAME = "BeSafe Network"
    SERVICE_API_KEY_REQUIRED = True
    SERVICE_URL = "https://besafe-network.com"
    SERVICE_HINT = ""
    API_BASE_URL = "https://besafe-network.com/api/v2"

    @staticmethod
    async def lookup(user_id: int, api_key: str) -> LookupResult:
        """Perform user lookup on BeSafe Network."""
        try:
            async with (
                aiohttp.ClientSession() as session,
                session.get(
                    f"{BeSafe.API_BASE_URL}/users/{user_id}",
                    headers={
                        "x-api-key": api_key,
                        "user-agent": user_agent,
                    },
                ) as resp,
            ):
                # Response 200 examples:
                # {
                #   "found": false,
                #   "id": null,
                #   "trustIndex": "ALL CLEAR",
                #   "threatLevel": "LOW",
                #   "message": "No safety incidents or records found for this identifier."
                # }
                # {
                #   "found": true,
                #   "id": "123456789012345678",
                #   "username": "example_user",
                #   "displayName": "Example User",
                #   "avatarUrl": "https://cdn.discordapp.com/avatars/...",
                #   "trustIndex": "BLACKLISTED",
                #   "threatLevel": "CRITICAL",
                #   "reputation": {
                #     "score": -20,
                #     "vouchCount": 0,
                #     "negativeCount": 5,
                #     "warningsCount": 2,
                #     "isTrusted": false
                #   },
                #   "ban": {
                #     "isBanned": true,
                #     "reason": "Confirmed raid coordination",
                #     "severity": "permanent",
                #     "bannedBy": "StaffTeam",
                #     "bannedAt": "2026-01-15T08:30:00Z",
                #     "case": {
                #       "caseNumber": "CASE-4123",
                #       "title": "Raid Coordination Ring",
                #       "severity": "permanent",
                #       "status": "active",
                #       "evidenceCount": 4
                #     }
                #   },
                #   "flags": {
                #     "isDangerous": true,
                #     "isThreat": true,
                #     "isSuspicious": false,
                #     "isTrusted": false,
                #     "isVerified": false,
                #     "isAdult": false
                #   },
                #   "unbanHistory": [],
                #   "vrchatAccounts": [
                #     { "vrchatUserId": "usr_8fa091bb-...", "vrchatUsername": "ExampleVRC", "isPrimary": true }
                #   ],
                #   "watchlistUrl": "/watchlist/CASE-4123"
                # }
                data = await resp.json()
                if data["found"] and data["ban"]["isBanned"]:
                    return LookupResult(
                        BeSafe.SERVICE_NAME,
                        "ban",
                        reason=data["ban"].get("reason"),
                        proof_url=urljoin(BeSafe.SERVICE_URL, data["watchlistUrl"])
                        if data.get("watchlistUrl")
                        else None,
                    )
                return LookupResult(BeSafe.SERVICE_NAME, "clear")
        except aiohttp.ClientConnectionError:
            return LookupResult(
                BeSafe.SERVICE_NAME,
                "error",
                reason="Could not connect to host",
            )
        except aiohttp.ClientError:
            pass  # All non-ClientConnectionError aiohttp exceptions are treated as malformed data
        except TypeError:
            pass  # resp.json() is None (malformed data)
        except KeyError:
            pass  # json element does not exist (malformed data)
        return LookupResult(
            BeSafe.SERVICE_NAME,
            "error",
            reason="Response data malformed",
        )
