import { v0 } from 'v0-sdk'

const V0_API_KEY = 'v1:team_fi4ghu5haf0zBKk3Fk51usga:vcp_6Ravv5Wkx7iyKiOQojH3Uc878gkQV3YNXIrZiyqw7CNGqZtgen3sPSG8'

async function createV0Chat() {
  const client = v0 || (await import('v0-sdk')).v0

  const result = await client.chats.create({
    chat: {
      modelId: 'v0-1.5-sm',
      system: 'You are a UI component designer. Create React components with Tailwind CSS.',
      messages: [{
        role: 'user',
        content: 'Design a complete React component library for an admin dashboard with Tailwind CSS, shadcn/ui style, dark mode. Components: avatar, badge, button, card, dialog, dropdown-menu, input, select, tabs, textarea, spinner, progress, sheet, confirm-dialog, form-field, separator, scroll-area.'
      }]
    }
  })

  console.log(JSON.stringify(result, null, 2))
  return result
}

createV0Chat().catch(console.error)